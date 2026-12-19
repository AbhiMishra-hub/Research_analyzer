from functools import lru_cache

from app.core.config import Settings, get_settings
from app.repositories.paper_repository import PaperRepository
from app.services.document_parser import DocumentParser
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.processing_service import ProcessingService
from app.services.rag_service import RAGService
from app.services.similar_papers_service import SimilarPapersService
from app.services.vector_store_service import VectorStoreService
from app.services.paper_analysis_service import PaperAnalysisService


@lru_cache
def get_repository() -> PaperRepository:
    settings = get_settings()
    return PaperRepository(settings.database_url)


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache
def get_vector_store_service() -> VectorStoreService:
    return VectorStoreService(get_embedding_service())


@lru_cache
def get_llm_service() -> LLMService:
    return LLMService(get_settings())


@lru_cache
def get_rag_service() -> RAGService:
    return RAGService(get_vector_store_service(), get_llm_service())


@lru_cache
def get_analysis_service() -> PaperAnalysisService:
    return PaperAnalysisService(get_vector_store_service(), get_llm_service())


@lru_cache
def get_similar_service() -> SimilarPapersService:
    return SimilarPapersService(get_settings(), get_embedding_service())


@lru_cache
def get_processing_service() -> ProcessingService:
    settings = get_settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return ProcessingService(
        get_repository(),
        DocumentParser(),
        get_vector_store_service(),
        settings.storage_dir,
    )
