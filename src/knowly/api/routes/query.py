
from fastapi import APIRouter

from src.knowly.api.schemas.query import (
    QueryRequest,
    QueryResponse,
)
from src.knowly.generation.service import generate_answer


router = APIRouter(tags=["Query"])


@router.post("/query", response_model=QueryResponse)
def query_knowly(request: QueryRequest):
    result = generate_answer(
        question=request.question,
    )

    return QueryResponse(
        answer=result.answer,
        sources=result.sources,
        has_context=result.has_context,
    )
