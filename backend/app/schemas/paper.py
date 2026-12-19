from pydantic import BaseModel


class PaperResponse(BaseModel):
    id: str
    filename: str
    title: str | None = None
    abstract: str | None = None
    status: str
    error: str | None = None
    created_at: str
    updated_at: str


class PaperStatusResponse(BaseModel):
    paper_id: str
    status: str
    error: str | None = None
