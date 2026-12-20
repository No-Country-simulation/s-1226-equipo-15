from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.attempt import Attempt
from app.services.mastery import ErrorIntento


class AttemptRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_errors_for_student(self, student_id: UUID) -> list[ErrorIntento]:
        result = await self._session.execute(
            select(Attempt.topic_id, Attempt.error_type).where(
                Attempt.student_id == student_id,
                Attempt.error_type.is_not(None),
            )
        )
        return [
            ErrorIntento(topic_id=row.topic_id, tipo=row.error_type)
            for row in result.all()
        ]
