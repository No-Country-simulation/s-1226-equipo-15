from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.course import Course
from app.db.models.topic import Topic
from app.schemas.profile import TopicNode, TopicPage


class CourseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def belongs_to_institution(
        self, course_id: UUID, institution_id: UUID
    ) -> bool:
        result = await self._session.execute(
            select(Course.id).where(
                Course.id == course_id,
                Course.institution_id == institution_id,
            )
        )
        return result.scalar_one_or_none() is not None


class TopicRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_for_course(
        self, course_id: UUID, limit: int, offset: int
    ) -> TopicPage:
        total = await self._session.scalar(
            select(func.count()).select_from(Topic).where(Topic.course_id == course_id)
        )
        result = await self._session.execute(
            select(Topic)
            .where(Topic.course_id == course_id)
            .order_by(Topic.position, Topic.id)
            .limit(limit)
            .offset(offset)
        )
        items = [
            TopicNode(
                id=row.id,
                parent_topic_id=row.parent_topic_id,
                title=row.title,
                position=row.position,
            )
            for row in result.scalars()
        ]
        return TopicPage(items=items, total=int(total or 0), limit=limit, offset=offset)

    async def titles_for(self, topic_ids: list[UUID]) -> dict[UUID, str]:
        if not topic_ids:
            return {}
        result = await self._session.execute(
            select(Topic.id, Topic.title).where(Topic.id.in_(topic_ids))
        )
        return {row.id: row.title for row in result.all()}
