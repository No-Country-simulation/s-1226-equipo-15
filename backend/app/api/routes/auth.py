from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import PrincipalDep
from app.schemas.errors import ErrorResponse

router = APIRouter(prefix="/auth", tags=["auth"])


class PrincipalResponse(BaseModel):
    institution_id: UUID
    student_id: UUID


@router.get(
    "/me",
    summary="Identidad resuelta de la petición",
    description=(
        "Devuelve la institución y el estudiante validados por la clave de API. "
        "No acepta ningún identificador en la petición: se resuelve en el servidor."
    ),
    responses={
        401: {"model": ErrorResponse, "description": "Clave ausente o inválida"},
        403: {"model": ErrorResponse, "description": "Estudiante de otra institución"},
        429: {"model": ErrorResponse, "description": "Límite de peticiones superado"},
    },
)
async def whoami(principal: PrincipalDep) -> PrincipalResponse:
    return PrincipalResponse(
        institution_id=principal.institution_id,
        student_id=principal.student_id,
    )
