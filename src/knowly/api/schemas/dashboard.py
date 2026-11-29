from pydantic import BaseModel

from src.knowly.api.schemas.document import DocumentResponse


class DashboardStatsResponse(BaseModel):
    total_documents: int
    embedded_documents: int
    total_chunks: int
    recent_documents: list[DocumentResponse]