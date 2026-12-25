from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.topic import Topic


class TopicRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, topic_id: UUID) -> Topic | None:
        return await self._session.get(Topic, topic_id)

    async def belongs_to_institution(
        self, topic_id: UUID, institution_id: UUID
    ) -> bool:
        result = await self._session.execute(
            select(Topic.id)
            .join(Topic.course)
            .where(
                Topic.id == topic_id, Topic.course.has(institution_id=institution_id)
            )
        )
        return result.scalar_one_or_none() is not None
