from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass(frozen=True)
class MasteryTopicRow:
    topic_id: UUID
    title: str
    position: int
    parent_topic_id: UUID | None
    level: Decimal
    attempts_count: int
    updated_at: datetime


@dataclass(frozen=True)
class AttemptRow:
    id: UUID
    topic_id: UUID
    score: Decimal
    error_type: str | None
    created_at: datetime


@dataclass(frozen=True)
class WeekPoint:
    week: date
    avg_score: float
    attempts: int


class ProgressRepository:
    """Consultas agregadas de progreso sobre mastery, attempts y topics."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def student_belongs_to_institution(
        self, student_id: UUID, institution_id: UUID
    ) -> bool:
        result = await self._session.execute(
            text(
                "SELECT 1 FROM students WHERE id = CAST(:sid AS uuid) "
                "AND institution_id = CAST(:iid AS uuid)"
            ),
            {"sid": str(student_id), "iid": str(institution_id)},
        )
        return result.scalar_one_or_none() is not None

    async def mastery_for(self, student_id: UUID) -> list[MasteryTopicRow]:
        result = await self._session.execute(
            text(
                "SELECT m.topic_id, t.title, t.position, t.parent_topic_id, "
                "m.level, m.attempts_count, m.updated_at "
                "FROM mastery m JOIN topics t ON t.id = m.topic_id "
                "WHERE m.student_id = CAST(:sid AS uuid) "
                "ORDER BY t.position, t.id"
            ),
            {"sid": str(student_id)},
        )
        return [
            MasteryTopicRow(
                topic_id=row.topic_id,
                title=row.title,
                position=row.position,
                parent_topic_id=row.parent_topic_id,
                level=row.level,
                attempts_count=row.attempts_count,
                updated_at=row.updated_at,
            )
            for row in result.all()
        ]

    async def attempts_for(self, student_id: UUID, limit: int = 50) -> list[AttemptRow]:
        result = await self._session.execute(
            text(
                "SELECT id, topic_id, score, error_type, created_at FROM attempts "
                "WHERE student_id = CAST(:sid AS uuid) "
                "ORDER BY created_at DESC LIMIT :lim"
            ),
            {"sid": str(student_id), "lim": limit},
        )
        return [
            AttemptRow(
                id=row.id,
                topic_id=row.topic_id,
                score=row.score,
                error_type=row.error_type,
                created_at=row.created_at,
            )
            for row in result.all()
        ]

    async def weekly_evolution(
        self, student_id: UUID, weeks: int = 4
    ) -> list[WeekPoint]:
        since = datetime.now(UTC) - timedelta(weeks=weeks)
        result = await self._session.execute(
            text(
                "SELECT date_trunc('week', created_at)::date AS week, "
                "ROUND(AVG(score), 2) AS avg_score, COUNT(*) AS attempts "
                "FROM attempts WHERE student_id = CAST(:sid AS uuid) "
                "AND created_at >= CAST(:since AS timestamptz) "
                "GROUP BY 1 ORDER BY 1"
            ),
            {"sid": str(student_id), "since": since},
        )
        return [
            WeekPoint(
                week=row.week,
                avg_score=float(row.avg_score),
                attempts=int(row.attempts),
            )
            for row in result.all()
        ]
