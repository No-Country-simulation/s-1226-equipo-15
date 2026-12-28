from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.rubric import Criterion

QuestionType = Literal["multiple_choice", "short_answer"]
Difficulty = Literal["facil", "media", "dificil"]


class QuizOption(BaseModel):
    texto: str = Field(min_length=1)


class GeneratedQuestion(BaseModel):
    type: QuestionType
    prompt: str = Field(min_length=1)
    options: list[QuizOption] = Field(default_factory=list)
    difficulty: Difficulty
    rubric: list[Criterion] = Field(min_length=1, max_length=3)
    source_ref: str = Field(min_length=1)


class QuizPayload(BaseModel):
    questions: list[GeneratedQuestion] = Field(min_length=1)
