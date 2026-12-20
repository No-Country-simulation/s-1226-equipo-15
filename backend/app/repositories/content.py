from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.content_chunk import ContentChunk
from app.schemas.retrieval import RetrievedChunk

MAX_K = 100


class ContentChunkRepository:
    """Recuperación vectorial. No decide qué hacer con los fragmentos."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def search(
        self, embedding: list[float], topic_id: UUID | None = None, k: int = 5
    ) -> list[RetrievedChunk]:
        if not 1 <= k <= MAX_K:
            raise ValueError(f"k debe estar entre 1 y {MAX_K}")
        distance = ContentChunk.embedding.cosine_distance(embedding).label("distance")
        statement = select(
            ContentChunk.id,
            ContentChunk.topic_id,
            ContentChunk.text,
            ContentChunk.source_ref,
            distance,
        )
        if topic_id is not None:
            statement = statement.where(ContentChunk.topic_id == topic_id)
        result = await self._session.execute(statement.order_by(distance).limit(k))
        return [
            RetrievedChunk(
                id=row.id,
                topic_id=row.topic_id,
                text=row.text,
                source_ref=row.source_ref,
                distance=float(row.distance),
            )
            for row in result.all()
        ]
