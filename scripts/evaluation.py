
from sqlalchemy import select
from src.knowly.db.models import DocumentChunk
from src.knowly.db.session import AsyncSessionLocal

DOCUMENT_ID = "1197660b-a0b3-4cbb-9451-1824fde4030f"


async def inspect_fieldnote_chunks():
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(DocumentChunk)
            .where(DocumentChunk.document_id == DOCUMENT_ID)
            .order_by(DocumentChunk.chunk_index)
        )

        chunks = result.scalars().all()

        for chunk in chunks:
            print(f"\n{'=' * 60}")
            print(f"CHUNK {chunk.chunk_index}")
            print(f"{'=' * 60}")
            print(chunk.content)


if __name__ == "__main__":
    import asyncio
    asyncio.run(inspect_fieldnote_chunks())
