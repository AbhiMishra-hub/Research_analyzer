from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from app.services.embedding_service import EmbeddingService


class VectorStoreService:
    def __init__(self, embedding_service: EmbeddingService) -> None:
        self.embedding_service = embedding_service

    def create(self, chunks: list[Document], paper_id: str, storage_dir: Path) -> Path:
        vector_path = storage_dir / "vectorstores" / paper_id
        vector_path.mkdir(parents=True, exist_ok=True)
        vector_store = FAISS.from_documents(chunks, self.embedding_service.create())
        vector_store.save_local(str(vector_path))
        return vector_path

    def load(self, vector_path: Path) -> FAISS:
        if not vector_path.exists():
            raise RuntimeError("The paper vector index is unavailable.")
        return FAISS.load_local(
            str(vector_path),
            self.embedding_service.create(),
            allow_dangerous_deserialization=True,
        )

    @staticmethod
    def search(
        vector_store: FAISS,
        query: str,
        k: int = 7,
        sections: list[str] | None = None,
    ) -> list[Document]:
        """Retrieve general matches, optionally prioritizing matching headings.

        This ports the notebook's section-first retrieval: inspect all FAISS
        candidates for section matches, then supplement with general semantic
        matches so the answer still has context when a heading is missing.
        """
        if not sections:
            return vector_store.similarity_search(query, k=k)

        section_terms = [section.lower() for section in sections]
        section_matches = vector_store.similarity_search(
            query,
            k=min(4, k),
            fetch_k=int(vector_store.index.ntotal),
            filter=lambda metadata: any(
                term in (metadata.get("section") or "").lower()
                for term in section_terms
            ),
        )
        seen = {document.page_content for document in section_matches}
        general_matches = vector_store.similarity_search(query, k=min(3, k))
        return (section_matches + [
            document for document in general_matches
            if document.page_content not in seen
        ])[:k]
