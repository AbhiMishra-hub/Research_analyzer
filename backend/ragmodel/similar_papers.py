"""
Find similar research papers with Semantic Scholar (free, no GPU, no paid API).

Use as a script:
    python similar_papers.py --title "Your paper title" --top 5
    python similar_papers.py --id arXiv:1706.03762 --top 5
    python similar_papers.py --id DOI:10.1007/s40747-024-01760-1

Use from the notebook:
    from similar_papers import find_similar_papers, show_similar
    seeds, similar = find_similar_papers(title, abstract)
    show_similar(seeds, similar)

Optional: set SEMANTIC_SCHOLAR_API_KEY (free key from semanticscholar.org/product/api)
to avoid rate limits. Never hard-code a fake key: a wrong key makes requests fail.
"""
import argparse
import json
import os
import re
import time

import requests

API_KEY = os.environ.get("SEMANTIC_SCHOLAR_API_KEY") or None
FIELDS = "paperId,title,abstract,year,authors,citationCount,url"
GRAPH = "https://api.semanticscholar.org/graph/v1"
RECS = "https://api.semanticscholar.org/recommendations/v1/papers"
CACHE_FILE = "similar_papers.json"


# ---------- HTTP helper with retry ----------
def _request(method, url, **kwargs):
    headers = {"x-api-key": API_KEY} if API_KEY else {}
    wait = 3
    for attempt in range(1, 6):
        try:
            r = requests.request(method, url, headers=headers, timeout=30, **kwargs)
        except requests.RequestException as e:
            print("Network error:", e)
            return None
        if r.status_code not in (429, 500, 502, 503):
            return r
        if attempt == 5:
            break
        ra = r.headers.get("Retry-After", "")
        wait = int(ra) if ra.isdigit() else wait
        print(f"Semantic Scholar busy ({r.status_code}), waiting {wait}s (try {attempt}/5)")
        time.sleep(wait)
        wait = min(wait * 2, 30)
    return None


def _to_paper(p):
    return {
        "paperId": p.get("paperId"),
        "title": p.get("title") or "",
        "abstract": p.get("abstract") or "",
        "year": p.get("year"),
        "authors": [a.get("name") for a in p.get("authors") or []][:3],
        "citations": p.get("citationCount"),
        "url": p.get("url"),
    }


def _norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


# ---------- Step 1: find the paper (or close papers) inside Semantic Scholar ----------
def match_by_title(title):
    """Best exact-ish title match: your paper itself, if it is indexed."""
    r = _request("GET", f"{GRAPH}/paper/search/match", params={"query": title, "fields": FIELDS})
    if r is not None and r.status_code == 200:
        data = r.json().get("data") or []
        if data and data[0].get("paperId"):
            return _to_paper(data[0])
    return None


def search_by_title(title, limit=10):
    """Fallback: keyword search, used to get a few close papers as seeds."""
    r = _request("GET", f"{GRAPH}/paper/search", params={"query": title, "limit": limit, "fields": FIELDS})
    if r is None or r.status_code != 200:
        return []
    return [_to_paper(p) for p in r.json().get("data") or [] if p.get("paperId") and p.get("title")]


# ---------- Step 2: Semantic Scholar's recommendation model ----------
def recommend_for_one(paper_id, limit=40):
    r = _request("GET", f"{RECS}/forpaper/{paper_id}", params={"fields": FIELDS, "limit": limit, "from": "all-cs"})
    if r is None or r.status_code != 200:
        return []
    return [_to_paper(p) for p in r.json().get("recommendedPapers") or [] if p.get("paperId")]


def recommend_for_many(paper_ids, limit=40):
    time.sleep(1.1)  # free tier: ~1 request / second
    r = _request("POST", f"{RECS}/", params={"fields": FIELDS, "limit": limit},
                 json={"positivePaperIds": paper_ids, "negativePaperIds": []})
    if r is None or r.status_code != 200:
        return []
    return [_to_paper(p) for p in r.json().get("recommendedPapers") or [] if p.get("paperId")]


# ---------- Step 3 (optional): re-rank with a small LOCAL embedding model ----------
def rerank(own_text, papers, embed_model="qwen3-embedding:0.6b"):
    """Cosine similarity with your paper's abstract. Needs local Ollama; skipped if unavailable."""
    try:
        import numpy as np
        from langchain_ollama import OllamaEmbeddings
        emb = OllamaEmbeddings(model=embed_model)
        texts = [own_text] + [f"{p['title']}. {p['abstract']}"[:2000] for p in papers]
        v = np.array(emb.embed_documents(texts), dtype=float)
        v /= np.linalg.norm(v, axis=1, keepdims=True) + 1e-12
        for p, s in zip(papers, v[1:] @ v[0]):
            p["similarity"] = float(s)
        return sorted(papers, key=lambda p: p["similarity"], reverse=True)
    except Exception as e:
        print(f"(re-ranking skipped: {e})")
        for p in papers:
            p["similarity"] = None
        return papers


# ---------- Main entry point ----------
def find_similar_papers(title=None, abstract="", paper_id=None, top_n=5, refresh=False):
    key = paper_id or title
    if not key:
        raise ValueError("Give a title or a paper_id (arXiv:..., DOI:...)")

    if not refresh and os.path.exists(CACHE_FILE):
        cached = json.load(open(CACHE_FILE, encoding="utf-8"))
        if cached.get("key") == key and cached.get("similar"):
            print("Using saved results (refresh=True to search again)")
            return cached["seeds"], cached["similar"][:top_n]

    # 1) find seed paper(s)
    if paper_id:
        seeds = [{"paperId": paper_id, "title": paper_id, "abstract": "", "year": None,
                  "authors": [], "citations": None, "url": None}]
    else:
        own = match_by_title(title)
        seeds = [own] if own else search_by_title(title)[:4]
    if not seeds:
        print("Could not find the paper in Semantic Scholar. Try --id arXiv:XXXX or DOI:XXXX")
        return [], []

    # 2) recommendations
    ids = [s["paperId"] for s in seeds]
    recs = recommend_for_one(ids[0]) if len(ids) == 1 else recommend_for_many(ids)
    own_titles = {_norm(s["title"]) for s in seeds} | {_norm(title)}
    recs = [p for p in recs if p["paperId"] not in ids and _norm(p["title"]) not in own_titles]

    # 3) re-rank against your own abstract (if we have one)
    own_text = f"{title or ''}. {abstract}".strip(". ")
    ranked = rerank(own_text, recs)[:top_n] if own_text else recs[:top_n]
    for p in ranked:
        p.setdefault("similarity", None)

    if ranked:
        json.dump({"key": key, "seeds": seeds, "similar": ranked},
                  open(CACHE_FILE, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return seeds, ranked


def show_similar(seeds, papers):
    if not seeds or not papers:
        print("Nothing found. Wait a minute (rate limit), add a Semantic Scholar API key, or pass --id.")
        return
    print("Based on:", "; ".join(s["title"] for s in seeds), "\n")
    for i, p in enumerate(papers, 1):
        sim = f"  similarity {p['similarity']:.2f}" if p.get("similarity") is not None else ""
        cites = f" | {p['citations']} citations" if p.get("citations") is not None else ""
        print(f"{i}. {p['title']} ({p['year']}){sim}")
        print(f"   {', '.join(a for a in p['authors'] if a)}{cites}")
        print(f"   {p['url']}\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Find similar papers via Semantic Scholar")
    ap.add_argument("--title")
    ap.add_argument("--abstract", default="")
    ap.add_argument("--id", dest="paper_id", help="arXiv:XXXX.XXXXX, DOI:10.xxx/yyy or an S2 paper ID")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    s, sim = find_similar_papers(a.title, a.abstract, a.paper_id, a.top, a.refresh)
    show_similar(s, sim)
