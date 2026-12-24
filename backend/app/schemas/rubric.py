from __future__ import annotations

from pydantic import BaseModel, Field, RootModel


class Criterion(BaseModel):
    nombre: str = Field(min_length=1)
    peso: float = Field(gt=0, le=1)
    descripcion: str = Field(min_length=1)


class RubricCriteria(RootModel[list[Criterion]]):
    root: list[Criterion] = Field(min_length=1)


def validate_criteria(payload: object) -> list[Criterion]:
    """Valida el JSONB de `rubrics.criteria` contra el esquema de criterios."""
    return RubricCriteria.model_validate(payload).root
