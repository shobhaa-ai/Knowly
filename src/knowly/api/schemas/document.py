from pydantic import BaseModel
from datetime import datetime
from pydantic import BaseModel, Field




class DocumentUploadResponse(BaseModel):
    status: str
    document_id: str
    filename: str
    file_type: str | None = None
    sections_extracted: int | None = None
    message: str

class DocumentResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    status: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


class DocumentListResponse(BaseModel):
    total: int
    documents: list[DocumentResponse]

class DocumentDeleteResponse(BaseModel):
    message: str
    document_id: str
    deleted_vectors: int
    cleanup_warnings: list[str] = Field(default_factory=list)