from __future__ import annotations

from dataclasses import dataclass
from typing import cast
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.embeddings import FakeEmbedder
from app.core.errors import AppError, ForbiddenError
from app.core.llm import TextGenerator
from app.db.models.attempt import Attempt
from app.db.models.mastery import Mastery
from app.db.models.question import Question
from app.db.models.rubric import Rubric
from app.db.models.session import Session
from app.repositories.content import ContentChunkRepository
from app.repositories.evaluation import (
    AttemptRepository,
    QuestionRepository,
    RubricRepository,
)
from app.repositories.mastery import MasteryRepository
from app.repositories.topics import TopicRepository
from app.schemas.auth import Principal
from app.schemas.evaluator import CriterionResult
from app.schemas.quiz import Difficulty, QuestionType, QuizOption
from app.schemas.rubric import validate_criteria
from app.services.evaluator import EvaluatorService
from app.services.mastery import update_mastery
from app.services.quiz_generator import QuizGeneratorService
from app.services.retrieval import RetrievalService


@dataclass(frozen=True)
class QuizItem:
    id: UUID
    prompt: str
    type: QuestionType
    options: list[QuizOption]
    difficulty: Difficulty
    rubric_id: UUID
    source_ref: str | None


@dataclass(frozen=True)
class AttemptOutcome:
    attempt_id: UUID
    score: float
    feedback: str
    justificacion: list[CriterionResult]
    error_type: str | None
    topic_id: UUID
    level: float
    attempts_count: int


class QuizFlowService:
    """Orquesta generación y corrección reutilizando los servicios existentes."""

    def __init__(self, session: AsyncSession, *, generator: TextGenerator) -> None:
        self._session = session
        self._topics = TopicRepository(session)
        self._mastery = MasteryRepository(session)
        self._attempts = AttemptRepository(session)
        self._questions = QuestionRepository(session)
        self._rubrics = RubricRepository(session)
        self._retrieval = RetrievalService(
            ContentChunkRepository(session),
            FakeEmbedder(),
        )
        self._quiz_generator = QuizGeneratorService(generator)
        self._evaluator = EvaluatorService(generator)

    async def create_quiz(
        self, principal: Principal, *, topic_id: UUID, count: int
    ) -> list[QuizItem]:
        if not await self._topics.belongs_to_institution(
            topic_id, principal.institution_id
        ):
            raise ForbiddenError("El tema no pertenece a la institución de la clave.")

        current = await self._mastery.get(principal.student_id, topic_id)
        level = float(current.level) if current else 0.0
        topic = await self._topics.get(topic_id)
        query = topic.title if topic else str(topic_id)
        fragments = await self._retrieval.retrieve(query, topic_id=topic_id, k=5)
        history = await self._attempts.list_history(
            principal.student_id, topic_id, limit=50
        )
        errors_previos = sorted({a.error_type for a in history if a.error_type})

        generated = await self._quiz_generator.generate(
            topic_id=topic_id,
            level=level,
            fragments=fragments,
            errors_previos=errors_previos,
            count=count,
        )
        if not generated:
            raise AppError(
                "No hay material suficiente para generar el quiz.",
                code="insufficient_material",
                status_code=422,
            )

        items: list[QuizItem] = []
        for question in generated:
            rubric = Rubric(criteria=[c.model_dump() for c in question.rubric])
            self._session.add(rubric)
            await self._session.flush()
            row = Question(
                topic_id=topic_id,
                rubric_id=rubric.id,
                type=question.type,
                prompt=question.prompt,
                difficulty=question.difficulty,
            )
            self._session.add(row)
            await self._session.flush()
            items.append(
                QuizItem(
                    id=row.id,
                    prompt=question.prompt,
                    type=question.type,
                    options=question.options,
                    difficulty=question.difficulty,
                    rubric_id=rubric.id,
                    source_ref=question.source_ref,
                )
            )
        await self._session.commit()
        return items

    async def submit_attempt(
        self,
        principal: Principal,
        *,
        question_id: UUID,
        session_id: UUID,
        answer: str,
        idempotency_key: str | None = None,
    ) -> AttemptOutcome:
        if idempotency_key is not None:
            existing = await self._attempts.find_by_idempotency(
                principal.student_id, idempotency_key
            )
            if existing is not None:
                return await self._outcome_from(existing)

        question = await self._questions.get(question_id)
        if question is None:
            raise ForbiddenError("La pregunta no existe o no está disponible.")
        if not await self._topics.belongs_to_institution(
            question.topic_id, principal.institution_id
        ):
            raise ForbiddenError(
                "La pregunta no pertenece a la institución de la clave."
            )
        study_session = await self._session.get(Session, session_id)
        if study_session is None or study_session.student_id != principal.student_id:
            raise ForbiddenError("La sesión no pertenece al estudiante autenticado.")

        rubric = await self._rubrics.get(question.rubric_id)
        if rubric is None:
            raise AppError("La rúbrica de la pregunta no existe.", status_code=404)
        criteria = validate_criteria(rubric.criteria)
        evaluation = await self._evaluator.evaluate(
            question=question.prompt, criteria=criteria, answer=answer
        )
        score_10 = round(evaluation.score * 10, 2)

        try:
            attempt = await self._attempts.create(
                student_id=principal.student_id,
                topic_id=question.topic_id,
                question_id=question_id,
                session_id=session_id,
                answer=answer,
                score=score_10,
                feedback=evaluation.feedback,
                rubric_result=[item.model_dump() for item in evaluation.justificacion],
                error_type=evaluation.error_type,
                idempotency_key=idempotency_key,
            )
            current = await self._mastery.get(principal.student_id, question.topic_id)
            nivel = float(current.level) if current else 0.0
            intentos = current.attempts_count if current else 0
            if question.difficulty is None:
                raise AppError("La pregunta no tiene dificultad.", status_code=422)
            nuevo_nivel = update_mastery(
                nivel,
                score_10,
                cast(Difficulty, question.difficulty),
                intentos,
            )
            if current is None:
                self._session.add(
                    Mastery(
                        student_id=principal.student_id,
                        topic_id=question.topic_id,
                        level=nuevo_nivel,
                        attempts_count=1,
                    )
                )
            else:
                row = await self._session.get(
                    Mastery, (principal.student_id, question.topic_id)
                )
                if row is not None:
                    row.level = nuevo_nivel
                    row.attempts_count = intentos + 1
            await self._session.commit()
        except IntegrityError:
            await self._session.rollback()
            if idempotency_key is None:
                raise
            existing = await self._attempts.find_by_idempotency(
                principal.student_id, idempotency_key
            )
            if existing is None:
                raise
            return await self._outcome_from(existing)

        record = await self._mastery.get(principal.student_id, question.topic_id)
        return AttemptOutcome(
            attempt_id=attempt.id,
            score=score_10,
            feedback=evaluation.feedback,
            justificacion=evaluation.justificacion,
            error_type=evaluation.error_type,
            topic_id=question.topic_id,
            level=float(record.level) if record else float(nuevo_nivel),
            attempts_count=record.attempts_count if record else intentos + 1,
        )

    async def _outcome_from(self, attempt: Attempt) -> AttemptOutcome:
        record = await self._mastery.get(attempt.student_id, attempt.topic_id)
        return AttemptOutcome(
            attempt_id=attempt.id,
            score=float(attempt.score),
            feedback=attempt.feedback or "",
            justificacion=[
                CriterionResult.model_validate(item)
                for item in attempt.rubric_result
                if isinstance(item, dict)
            ],
            error_type=attempt.error_type,
            topic_id=attempt.topic_id,
            level=float(record.level) if record else 0.0,
            attempts_count=record.attempts_count if record else 0,
        )
