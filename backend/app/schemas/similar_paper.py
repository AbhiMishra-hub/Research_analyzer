from pydantic import BaseModel


class SimilarPaper(BaseModel):
    paperId: str
    title: str
    abstract: str = ""
    year: int | None = None
    authors: list[str] = []
    citations: int | None = None
    url: str | None = None
    similarity: float | None = None


class SimilarPapersResponse(BaseModel):
    seeds: list[SimilarPaper] = []
    similar: list[SimilarPaper] = []
