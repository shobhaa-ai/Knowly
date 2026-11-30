import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)

from sqlalchemy.ext.asyncio import AsyncSession

from src.knowly.api.schemas.document import (
    DocumentUploadResponse,
)
from src.knowly.db.session import get_db
from src.knowly.ingestion.service import ingest_file
from fastapi import Query

from src.knowly.api.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
)
from src.knowly.db.repositories.document import (
    get_document,
    list_documents,
)

from src.knowly.api.schemas.document import (
    DocumentDeleteResponse,
)
from src.knowly.documents.service import remove_document
from src.knowly.embeddings.service import embed_document
from src.knowly.chunking.service import chunk_document
from src.knowly.db.models import Document

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".md",
    ".txt",
    ".html",
}

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

TEMP_DIR = Path("storage/temp")


@router.post(
    "",
    response_model=DocumentUploadResponse,
)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="A filename is required.",
        )

    # Prevent path traversal and extract the extension.
    filename = file.filename.replace("\\", "/").split("/")[-1]
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Upload PDF, Markdown, TXT, or HTML.",
        )

    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    temp_path = TEMP_DIR / f"{uuid.uuid4().hex}{extension}"
    file_size = 0

    try:
        # Stream the upload to disk instead of loading
        # the entire file into memory.
        with temp_path.open("wb") as temp_file:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 20 MB upload limit.",
                    )

                temp_file.write(chunk)

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        result = await ingest_file(
            file_path=temp_path,
            db=db,
            original_filename=filename,
        )

        document_id = result["document_id"]
        is_duplicate = result["status"] == "duplicate"

        # Process new documents and recover previously incomplete uploads.
        if not is_duplicate or result["status"] == "duplicate":
            document = await db.get(Document, document_id)

            if document and document.status != "embedded":

                # Step 1: Generate and persist chunks.
                await chunk_document(
                    document_id=document_id,
                    db=db,
                    strategy="recursive",
                )

                # Step 2: Generate and store embeddings.
                await embed_document(
                    document_id=document_id,
                    db=db,
                )

        final_status = "embedded" if (
            not is_duplicate or (
                document and document.status == "embedded"
            )
        ) else result["status"]

        return DocumentUploadResponse(
            status=result["status"],
            document_id=result["document_id"],
            filename=result["filename"],
            file_type=result.get("file_type"),
            sections_extracted=result.get("sections_extracted"),
            message=(
                "Document already exists."
                if is_duplicate
                else "Document uploaded, processed, and embedded successfully."
            ),
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        if temp_path.exists():
            temp_path.unlink()

        await file.close()


@router.get(
    "",
    response_model=DocumentListResponse,
)
async def get_all_documents(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    documents = await list_documents(
        db=db,
        skip=skip,
        limit=limit,
    )

    return DocumentListResponse(
        total=len(documents),
        documents=documents,
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
async def get_document_by_id(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    document = await get_document(
        db=db,
        document_id=document_id,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return document

@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse,
)
async def delete_document_endpoint(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    result = await remove_document(
        document_id=document_id,
        db=db,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return DocumentDeleteResponse(
        message="Document deleted successfully.",
        document_id=result["document_id"],
        deleted_vectors=result["deleted_vectors"],
        cleanup_warnings=result["cleanup_warnings"],
    )