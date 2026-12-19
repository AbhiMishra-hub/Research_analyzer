import logging
from pathlib import Path

from langchain_core.documents import Document

from app.repositories.paper_repository import PaperRepository
from app.services.document_parser import DocumentParser
from app.services.paper_analysis_service import PaperAnalysisService
from app.services.vector_store_service import VectorStoreService

logger = logging.getLogger(__name__)


class ProcessingService:
    def __init__(
        self,
        repository: PaperRepository,
        parser: DocumentParser,
        vector_store_service: VectorStoreService,
        storage_dir: Path,
    ) -> None:
        self.repository = repository
        self.parser = parser
        self.vector_store_service = vector_store_service
        self.storage_dir = storage_dir

    def process(self, paper_id: str) -> None:
        paper = self.repository.get(paper_id)
        if not paper:
            return
        try:
            self.repository.update(paper_id, status="processing", error=None)
            chunks = self.parser.parse(paper["file_path"])
            vector_path = self.vector_store_service.create(chunks, paper_id, self.storage_dir)
            title = self._get_title(chunks)
            abstract = self._get_abstract(chunks)
            self.repository.update(
                paper_id,
                status="completed",
                title=title,
                abstract=abstract,
                vector_path=str(vector_path),
                error=None,
            )
        except Exception as exc:
            logger.exception("Failed to process paper %s", paper_id)
            self.repository.update(paper_id, status="failed", error=str(exc))

    @staticmethod
    def _get_title(chunks: list[Document]) -> str:
        if not chunks:
            return "Untitled paper"
        section = chunks[0].metadata.get("section") or ""
        candidate = section.split(" > ")[0].strip()
        if candidate and candidate.lower() != "document":
            return candidate
        first_line = chunks[0].page_content.strip().splitlines()[0].strip()
        return first_line[:240] if first_line else "Untitled paper"

    @staticmethod
    def _get_abstract(chunks: list[Document]) -> str:
        import re

        text = "\n".join(chunk.page_content for chunk in chunks[:10])
        match = re.search(r"(?is)\babstract\b\s*[-:.]*\s*(.+?)(?:\bindex terms\b|\bkeywords?\b|\n\s*(?:I|1)\.?\s+introduction)", text)
        if match:
            return match.group(1).strip()[:4000]
        return chunks[0].page_content[:1500].strip() if chunks else ""
