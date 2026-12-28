from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.evaluator import CriterionResult
from app.schemas.quiz import Difficulty, QuestionType, QuizOption


class QuizCreateRequest(BaseModel):
    topic_id: UUID
    count: int = Field(default=3, ge=1, le=10)


class QuestionView(BaseModel):
    id: UUID
    prompt: str
    type: QuestionType
    options: list[QuizOption]
    difficulty: Difficulty
    rubric_id: UUID
    source_ref: str | None


class QuizResponse(BaseModel):
    questions: list[QuestionView]


class AttemptCreateRequest(BaseModel):
    question_id: UUID
    session_id: UUID
    answer: str = Field(min_length=1, max_length=4000)
    idempotency_key: str | None = Field(default=None, min_length=8, max_length=100)


class MasteryView(BaseModel):
    topic_id: UUID
    level: float
    attempts_count: int


class AttemptResponse(BaseModel):
    attempt_id: UUID
    score: float
    feedback: str
    justificacion: list[CriterionResult]
    error_type: str | None
    mastery: MasteryView
