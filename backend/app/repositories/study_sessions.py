from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.session import Session


class StudySessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def last_activity_for(self, student_id: UUID) -> datetime | None:
        return await self._session.scalar(
            select(func.max(Session.last_activity_at)).where(
                Session.student_id == student_id
            )
        )
