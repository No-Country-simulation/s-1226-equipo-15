from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.attempt import Attempt
from app.db.models.question import Question
from app.db.models.rubric import Rubric


class RubricRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, rubric_id: UUID) -> Rubric | None:
        return await self._session.get(Rubric, rubric_id)

    async def list_all(self) -> list[Rubric]:
        result = await self._session.execute(select(Rubric).order_by(Rubric.created_at))
        return list(result.scalars())


class QuestionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, question_id: UUID) -> Question | None:
        return await self._session.get(Question, question_id)

    async def list_for_topic(
        self, topic_id: UUID, limit: int = 50, offset: int = 0
    ) -> list[Question]:
        result = await self._session.execute(
            select(Question)
            .where(Question.topic_id == topic_id)
            .order_by(Question.created_at, Question.id)
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars())


class AttemptRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        student_id: UUID,
        topic_id: UUID,
        question_id: UUID,
        session_id: UUID,
        answer: str,
        score: Decimal | float,
        rubric_result: list[object],
        feedback: str | None = None,
        error_type: str | None = None,
        idempotency_key: str | None = None,
    ) -> Attempt:
        attempt = Attempt(
            student_id=student_id,
            topic_id=topic_id,
            question_id=question_id,
            session_id=session_id,
            answer=answer,
            score=score,
            feedback=feedback,
            rubric_result=rubric_result,
            error_type=error_type,
            idempotency_key=idempotency_key,
        )
        self._session.add(attempt)
        await self._session.flush()
        return attempt

    async def find_by_idempotency(
        self, student_id: UUID, idempotency_key: str
    ) -> Attempt | None:
        result = await self._session.execute(
            select(Attempt).where(
                Attempt.student_id == student_id,
                Attempt.idempotency_key == idempotency_key,
            )
        )
        return result.scalar_one_or_none()

    async def list_history(
        self, student_id: UUID, topic_id: UUID, limit: int = 50
    ) -> list[Attempt]:
        result = await self._session.execute(
            select(Attempt)
            .where(Attempt.student_id == student_id, Attempt.topic_id == topic_id)
            .order_by(Attempt.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars())

    async def count_for_question(self, student_id: UUID, question_id: UUID) -> int:
        return int(
            await self._session.scalar(
                select(func.count())
                .select_from(Attempt)
                .where(
                    Attempt.student_id == student_id,
                    Attempt.question_id == question_id,
                )
            )
            or 0
        )
