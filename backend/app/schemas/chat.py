from typing import Annotated

from pydantic import BaseModel, StringConstraints


class ChatRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]


class SourceResponse(BaseModel):
    page: int | None = None
    section: str | None = None
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceResponse] = []
