from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.mastery import Mastery
from app.schemas.mastery import MasteryRecord


class MasteryRepository:
    """Lectura de dominio por estudiante. Las escrituras llegan con CAT-27."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_for_student(self, student_id: UUID) -> list[MasteryRecord]:
        result = await self._session.execute(
            select(Mastery).where(Mastery.student_id == student_id)
        )
        return [
            MasteryRecord(
                student_id=row.student_id,
                topic_id=row.topic_id,
                level=row.level,
                attempts_count=row.attempts_count,
                updated_at=row.updated_at,
            )
            for row in result.scalars()
        ]

    async def get(self, student_id: UUID, topic_id: UUID) -> MasteryRecord | None:
        row = await self._session.get(Mastery, (student_id, topic_id))
        if row is None:
            return None
        return MasteryRecord(
            student_id=row.student_id,
            topic_id=row.topic_id,
            level=row.level,
            attempts_count=row.attempts_count,
            updated_at=row.updated_at,
        )
