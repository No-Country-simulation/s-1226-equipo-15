from __future__ import annotations

from pydantic import BaseModel, Field


class CriterionResult(BaseModel):
    nombre: str = Field(min_length=1)
    puntaje: float = Field(ge=0, le=1)
    comentario: str = Field(min_length=1)


class EvaluationResult(BaseModel):
    score: float = Field(ge=0, le=1)
    feedback: str = Field(min_length=1)
    justificacion: list[CriterionResult] = Field(min_length=1)
    error_type: str | None = None
