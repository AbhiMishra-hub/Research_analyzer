import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, UploadFile, File

from app.api.dependencies import get_processing_service, get_repository
from app.core.config import Settings, get_settings
from app.repositories.paper_repository import PaperRepository
from app.services.processing_service import ProcessingService
from app.utils.exceptions import not_found
from app.utils.file_validation import safe_filename, validate_pdf

router = APIRouter(prefix="/api/v1/papers", tags=["papers"])


@router.post("/upload")
async def upload_paper(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
    repository: PaperRepository = Depends(get_repository),
    processing: ProcessingService = Depends(get_processing_service),
) -> dict:
    try:
        data = await validate_pdf(file, settings.max_upload_mb)
    except ValueError as exc:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    paper_id = str(uuid.uuid4())
    upload_dir = settings.storage_dir / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{paper_id}_{safe_filename(file.filename or 'paper.pdf')}"
    file_path.write_bytes(data)
    paper = repository.create(paper_id, safe_filename(file.filename or "paper.pdf"), str(file_path))
    repository.update(paper_id, status="processing")
    background_tasks.add_task(processing.process, paper_id)
    paper["status"] = "processing"
    return paper


@router.get("")
async def list_papers(repository: PaperRepository = Depends(get_repository)) -> list[dict]:
    return repository.list()


@router.get("/{paper_id}")
async def get_paper(paper_id: str, repository: PaperRepository = Depends(get_repository)) -> dict:
    paper = repository.get(paper_id)
    if not paper:
        raise not_found(paper_id)
    return paper


@router.get("/{paper_id}/status")
async def paper_status(paper_id: str, repository: PaperRepository = Depends(get_repository)) -> dict:
    paper = repository.get(paper_id)
    if not paper:
        raise not_found(paper_id)
    return {"paper_id": paper_id, "status": paper["status"], "error": paper.get("error")}


@router.delete("/{paper_id}")
async def delete_paper(paper_id: str, repository: PaperRepository = Depends(get_repository), settings: Settings = Depends(get_settings)) -> dict:
    paper = repository.get(paper_id)
    if not paper:
        raise not_found(paper_id)
    file_path = Path(paper["file_path"])
    if file_path.exists():
        file_path.unlink()
    vector_path = Path(paper["vector_path"]) if paper.get("vector_path") else None
    if vector_path and vector_path.exists():
        shutil.rmtree(vector_path)
    similar_file = settings.storage_dir / "similar" / f"{paper_id}.json"
    if similar_file.exists():
        similar_file.unlink()
    repository.delete(paper_id)
    return {"paper_id": paper_id, "deleted": True}
