from fastapi import APIRouter, Depends
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from src.knowly.db.session import get_db
from src.knowly.db.models import Document, DocumentChunk

from src.knowly.api.schemas.dashboard import DashboardStatsResponse


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "/stats",
    response_model=DashboardStatsResponse,
)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
):
    total_documents = await db.scalar(
        select(func.count()).select_from(Document)
    )

    embedded_documents = await db.scalar(
        select(func.count())
        .select_from(Document)
        .where(Document.status == "embedded")
    )

    total_chunks = await db.scalar(
        select(func.count()).select_from(DocumentChunk)
    )

    recent_result = await db.execute(
        select(Document)
        .order_by(desc(Document.created_at))
        .limit(5)
    )

    recent_documents = recent_result.scalars().all()

    return DashboardStatsResponse(
        total_documents=total_documents or 0,
        embedded_documents=embedded_documents or 0,
        total_chunks=total_chunks or 0,
        recent_documents=recent_documents,
    )