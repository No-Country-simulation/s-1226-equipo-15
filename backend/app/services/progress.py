from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol, runtime_checkable
from uuid import UUID

from app.core.errors import ForbiddenError
from app.repositories.progress import AttemptRow, MasteryTopicRow, WeekPoint
from app.schemas.auth import Principal
from app.services.mastery import ErrorIntento, detectar_errores_recurrentes
from app.services.planner import PlannerService, PlanStep, StudentProfile, TopicProfile


@runtime_checkable
class ProgressStore(Protocol):
    async def mastery_for(self, student_id: UUID) -> list[MasteryTopicRow]: ...

    async def attempts_for(
        self, student_id: UUID, limit: int = 50
    ) -> list[AttemptRow]: ...

    async def weekly_evolution(
        self, student_id: UUID, weeks: int = 4
    ) -> list[WeekPoint]: ...


@dataclass(frozen=True)
class TopicProgress:
    topic_id: UUID
    title: str
    position: int
    level: float
    attempts_count: int


@dataclass(frozen=True)
class AttemptHistory:
    id: UUID
    topic_id: UUID
    score: float
    error_type: str | None
    created_at: datetime


@dataclass(frozen=True)
class WeekProgress:
    week: date
    avg_score: float
    attempts: int


@dataclass(frozen=True)
class ProgressReport:
    student_id: UUID
    topics: list[TopicProgress]
    weekly: list[WeekProgress]
    recent_attempts: list[AttemptHistory]
    weakest_topics: list[TopicProgress]
    next_steps: list[PlanStep]


class ProgressService:
    """Perfil de progreso y siguientes pasos; reutilizable por API y MCP."""

    def __init__(
        self, repository: ProgressStore, planner: PlannerService | None = None
    ) -> None:
        self._repo = repository
        self._planner = planner or PlannerService()

    def _verify(self, principal: Principal, student_id: UUID) -> None:
        if student_id != principal.student_id:
            raise ForbiddenError(
                "Un estudiante solo puede consultar su propio progreso."
            )

    async def _build_profile(self, student_id: UUID) -> StudentProfile:
        rows = await self._repo.mastery_for(student_id)
        attempts = await self._repo.attempts_for(student_id)
        errors = detectar_errores_recurrentes(
            [ErrorIntento(a.topic_id, a.error_type) for a in attempts if a.error_type]
        )
        last_by_topic: dict[UUID, datetime] = {}
        for attempt in attempts:
            last_by_topic.setdefault(attempt.topic_id, attempt.created_at)
        ids = {row.topic_id for row in rows}
        topics = [
            TopicProfile(
                id=row.topic_id,
                title=row.title,
                level=float(row.level),
                attempts_count=row.attempts_count,
                last_practiced_at=last_by_topic.get(row.topic_id),
                prerequisite_ids=(
                    (row.parent_topic_id,) if row.parent_topic_id in ids else ()
                ),
                recurrent_errors=tuple(errors.get(row.topic_id, ())),
            )
            for row in rows
        ]
        return StudentProfile(student_id=student_id, topics=topics)

    async def next_step(self, principal: Principal, student_id: UUID) -> list[PlanStep]:
        self._verify(principal, student_id)
        return self._planner.plan(await self._build_profile(student_id))

    async def progress(self, principal: Principal, student_id: UUID) -> ProgressReport:
        self._verify(principal, student_id)
        rows = await self._repo.mastery_for(student_id)
        topics = [
            TopicProgress(
                topic_id=r.topic_id,
                title=r.title,
                position=r.position,
                level=float(r.level),
                attempts_count=r.attempts_count,
            )
            for r in rows
        ]
        attempts = await self._repo.attempts_for(student_id)
        weekly = [
            WeekProgress(week=w.week, avg_score=w.avg_score, attempts=w.attempts)
            for w in await self._repo.weekly_evolution(student_id)
        ]
        weakest = sorted(topics, key=lambda t: (t.level, t.title))[:3]
        steps = self._planner.plan(await self._build_profile(student_id))
        return ProgressReport(
            student_id=student_id,
            topics=topics,
            weekly=weekly,
            recent_attempts=[
                AttemptHistory(
                    id=a.id,
                    topic_id=a.topic_id,
                    score=float(a.score),
                    error_type=a.error_type,
                    created_at=a.created_at,
                )
                for a in attempts
            ],
            weakest_topics=weakest,
            next_steps=steps,
        )
