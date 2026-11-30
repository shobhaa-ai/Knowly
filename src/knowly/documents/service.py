import asyncio
import logging

from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from src.knowly.db.repositories.document import get_document
from src.knowly.vectorstore.repository import delete_document_vectors
from src.knowly.core.config import settings



logger = logging.getLogger(__name__)


async def remove_document(
    document_id: str,
    db: AsyncSession,
):
    # 1. Find the document.
    document = await get_document(
        db=db,
        document_id=document_id,
    )

    if document is None:
        return None

    # Capture file paths before deleting the database record.
    raw_path = Path(document.storage_path)
    processed_path = (
        settings.PROCESSED_DOCUMENTS_DIRECTORY
        / f"{document_id}.json"
    )
    try:
        # 2. Delete vectors. Chroma operations are synchronous,
        # so run them outside the async event loop.
        deleted_vectors = await asyncio.to_thread(
            delete_document_vectors,
            document_id,
        )

        # 3. Delete the database record.
        # The configured relationship/FK cascade handles its chunks.
        await db.delete(document)
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    # 4. Remove files only after the database commit succeeds.
    cleanup_warnings = []

    for path in (raw_path, processed_path):
        try:
            await asyncio.to_thread(
                path.unlink,
                missing_ok=True,
            )
        except OSError:
            logger.exception(
                "Could not remove document file: %s",
                path,
            )
            cleanup_warnings.append(path.name)

    return {
        "document_id": document_id,
        "deleted_vectors": deleted_vectors,
        "cleanup_warnings": cleanup_warnings,
    }