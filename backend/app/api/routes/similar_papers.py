from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_repository, get_similar_service
from app.repositories.paper_repository import PaperRepository
from app.schemas.similar_paper import SimilarPapersResponse
from app.services.similar_papers_service import SimilarPapersError, SimilarPapersService
from app.utils.exceptions import not_found, service_error

router = APIRouter(prefix="/api/v1/papers", tags=["similar papers"])


@router.get("/{paper_id}/similar", response_model=SimilarPapersResponse)
async def similar(
    paper_id: str,
    top_n: int = Query(default=5, ge=1, le=20),
    refresh: bool = False,
    repository: PaperRepository = Depends(get_repository),
    service: SimilarPapersService = Depends(get_similar_service),
) -> SimilarPapersResponse:
    paper = repository.get(paper_id)
    if not paper:
        raise not_found(paper_id)
    if paper["status"] != "completed":
        raise service_error("The paper is still processing.")
    try:
        result = service.find(
            paper_id,
            paper.get("title") or "Untitled paper",
            paper.get("abstract") or "",
            top_n,
            refresh,
        )
        return SimilarPapersResponse(**result)
    except SimilarPapersError as exc:
        raise service_error(str(exc)) from exc
