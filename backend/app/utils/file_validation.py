import re
from pathlib import Path

from fastapi import UploadFile


async def validate_pdf(file: UploadFile, max_mb: int) -> bytes:
    content_type = (file.content_type or "").lower()
    if content_type not in {"application/pdf", "application/x-pdf"}:
        raise ValueError("Only PDF files are supported.")
    data = await file.read()
    if not data:
        raise ValueError("The uploaded PDF is empty.")
    if len(data) > max_mb * 1024 * 1024:
        raise ValueError(f"The PDF exceeds the {max_mb} MB limit.")
    if data[:5] != b"%PDF-":
        raise ValueError("The uploaded file is not a valid PDF.")
    return data


def safe_filename(filename: str) -> str:
    name = Path(filename or "paper.pdf").name
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._") or "paper.pdf"
