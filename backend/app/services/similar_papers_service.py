import json
import logging
import re
import time
from pathlib import Path

import numpy as np
import requests

from app.core.config import Settings
from app.services.embedding_service import EmbeddingService

logger = logging.getLogger(__name__)


class SimilarPapersError(RuntimeError):
    pass


class SimilarPapersService:
    def __init__(self, settings: Settings, embedding_service: EmbeddingService) -> None:
        self.settings = settings
        self.embedding_service = embedding_service
        self.graph = "https://api.semanticscholar.org/graph/v1"
        self.recs = "https://api.semanticscholar.org/recommendations/v1/papers"
        self.fields = "paperId,title,abstract,year,authors,citationCount,url"

    def _request(self, method: str, url: str, **kwargs):
        headers = {"x-api-key": self.settings.semantic_scholar_api_key} if self.settings.semantic_scholar_api_key else {}
        wait = 3
        for attempt in range(1, 6):
            try:
                response = requests.request(method, url, headers=headers, timeout=30, **kwargs)
            except requests.RequestException as exc:
                raise SimilarPapersError(f"Semantic Scholar network error: {exc}") from exc
            if response.status_code not in {429, 500, 502, 503}:
                return response
            retry_after = response.headers.get("Retry-After", "")
            wait = int(retry_after) if retry_after.isdigit() else wait
            if attempt == 5:
                break
            time.sleep(wait)
            wait = min(wait * 2, 30)
        raise SimilarPapersError(f"Semantic Scholar is busy (HTTP {response.status_code}).")

    @staticmethod
    def _to_paper(paper: dict) -> dict:
        return {
            "paperId": paper.get("paperId"),
            "title": paper.get("title") or "",
            "abstract": paper.get("abstract") or "",
            "year": paper.get("year"),
            "authors": [author.get("name") for author in paper.get("authors") or []][:3],
            "citations": paper.get("citationCount"),
            "url": paper.get("url"),
        }

    @staticmethod
    def _norm(text: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()

    def find(self, paper_id: str, title: str, abstract: str, top_n: int = 5, refresh: bool = False) -> dict:
        cache_dir = Path(self.settings.storage_dir) / "similar"
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_file = cache_dir / f"{paper_id}.json"
        if not refresh and cache_file.exists():
            try:
                cache = json.loads(cache_file.read_text(encoding="utf-8"))
                if cache.get("similar"):
                    return {"seeds": cache.get("seeds", []), "similar": cache["similar"][:top_n]}
            except json.JSONDecodeError:
                cache_file.unlink(missing_ok=True)

        match = self._request(
            "GET",
            f"{self.graph}/paper/search/match",
            params={"query": title, "fields": self.fields},
        )
        if match.status_code == 200:
            data = match.json().get("data") or []
            seeds = [self._to_paper(data[0])] if data else []
        else:
            seeds = []
        if not seeds:
            search = self._request(
                "GET",
                f"{self.graph}/paper/search",
                params={"query": title, "limit": 10, "fields": self.fields},
            )
            if search.status_code == 200:
                seeds = [
                    self._to_paper(item)
                    for item in (search.json().get("data") or [])
                    if item.get("paperId") and item.get("title")
                ][:4]
        if not seeds:
            return {"seeds": [], "similar": []}

        seed_ids = [seed["paperId"] for seed in seeds]
        if len(seed_ids) == 1:
            recommendations = self._request(
                "GET",
                f"{self.recs}/forpaper/{seed_ids[0]}",
                params={"fields": self.fields, "limit": 40, "from": "all-cs"},
            )
            items = recommendations.json().get("recommendedPapers") or [] if recommendations.status_code == 200 else []
        else:
            time.sleep(1.1)
            recommendations = self._request(
                "POST",
                f"{self.recs}/",
                params={"fields": self.fields, "limit": 40},
                json={"positivePaperIds": seed_ids, "negativePaperIds": []},
            )
            items = recommendations.json().get("recommendedPapers") or [] if recommendations.status_code == 200 else []

        own_titles = {_norm(seed["title"]) for seed in seeds} | {_norm(title)}
        papers = [
            self._to_paper(item)
            for item in items
            if item.get("paperId") and item.get("title")
            and item["paperId"] not in seed_ids
            and self._norm(item["title"]) not in own_titles
        ]
        ranked = self._rerank(f"{title}. {abstract}".strip(". "), papers)
        ranked = ranked[:top_n]
        if ranked:
            cache_file.write_text(
                json.dumps({"seeds": seeds, "similar": ranked}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        return {"seeds": seeds, "similar": ranked}

    def _rerank(self, own_text: str, papers: list[dict]) -> list[dict]:
        if not papers:
            return []
        try:
            embeddings = self.embedding_service.create()
            texts = [own_text] + [f"{paper['title']}. {paper['abstract']}"[:2000] for paper in papers]
            vectors = np.array(embeddings.embed_documents(texts), dtype=float)
            vectors /= np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-12
            scores = vectors[1:] @ vectors[0]
            for paper, score in zip(papers, scores):
                paper["similarity"] = float(score)
            return sorted(papers, key=lambda paper: paper["similarity"], reverse=True)
        except Exception as exc:
            logger.warning("Similar-paper reranking skipped: %s", exc)
            for paper in papers:
                paper["similarity"] = None
            return papers
