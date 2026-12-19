from fastapi import APIRouter, Depends
from starlette.concurrency import run_in_threadpool

from app.api.dependencies import get_rag_service, get_repository
from app.repositories.paper_repository import PaperRepository
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import RAGService
from app.utils.exceptions import not_found, service_error

router = APIRouter(prefix="/api/v1/papers", tags=["chat"])


@router.post("/{paper_id}/chat", response_model=ChatResponse)
async def chat(
    paper_id: str,
    request: ChatRequest,
    repository: PaperRepository = Depends(get_repository),
    rag: RAGService = Depends(get_rag_service),
) -> ChatResponse:
    paper = repository.get(paper_id)
    if not paper:
        raise not_found(paper_id)
    if paper["status"] == "failed":
        raise service_error(paper.get("error") or "Paper processing failed.")
    if paper["status"] != "completed" or not paper.get("vector_path"):
        raise service_error("The paper is still processing.")
    try:
        return await run_in_threadpool(rag.ask, paper["vector_path"], request.question)
    except Exception as exc:
        raise service_error(f"Unable to answer this question: {exc}") from exc
