from langchain_ollama import OllamaEmbeddings

from app.core.config import Settings


class EmbeddingService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def create(self) -> OllamaEmbeddings:
        # Paper indexing and every RAG query must use the same embedding model.
        # Ollama Cloud credentials configure chat inference only; sending
        # embeddings to the cloud URL makes FAISS retrieval fail before chat runs.
        return OllamaEmbeddings(
            model=self.settings.ollama_embed_model,
            base_url=self.settings.ollama_local_base_url,
        )
