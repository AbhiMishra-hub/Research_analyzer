from fastapi import APIRouter, Depends

from app.api.dependencies import get_analysis_service, get_repository
from app.repositories.paper_repository import PaperRepository
from app.schemas.analysis import PaperAnalysisResponse
from app.services.document_parser import DocumentParser
from app.services.paper_analysis_service import PaperAnalysisService
from app.utils.exceptions import not_found, service_error

router = APIRouter(prefix="/api/v1/papers", tags=["analysis"])


@router.post("/{paper_id}/analyze", response_model=PaperAnalysisResponse)
async def analyze(
    paper_id: str,
    repository: PaperRepository = Depends(get_repository),
    analysis: PaperAnalysisService = Depends(get_analysis_service),
) -> PaperAnalysisResponse:
    paper = repository.get(paper_id)
    if not paper:
        raise not_found(paper_id)
    if paper["status"] == "failed":
        raise service_error(paper.get("error") or "Paper processing failed.")
    if paper["status"] != "completed" or not paper.get("vector_path"):
        raise service_error("The paper is still processing.")
    try:
        chunks = DocumentParser().parse(paper["file_path"])
        return analysis.analyze(paper["vector_path"], chunks)
    except Exception as exc:
        raise service_error(f"Unable to analyze this paper: {exc}") from exc
