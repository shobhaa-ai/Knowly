
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000,
        description="The question to ask Knowly.",
    )


class SourceResponse(BaseModel):
    source: str | None = None
    document_id: str | None = None
    chunk_index: int | None = None
    section_heading: str | None = None
    page_number: int | None = None
    content: str
    distance: float
    rerank_score: float | None = None


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]
    has_context: bool
