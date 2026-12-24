from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter

from app.api.deps import PrincipalDep, ProgressControllerDep
from app.schemas.errors import ErrorResponse
from app.schemas.progress_api import NextStepResponse, ProgressResponse

router = APIRouter(tags=["progress"])

ERRORS: dict[int | str, dict[str, object]] = {
    401: {"model": ErrorResponse, "description": "Clave ausente o inválida"},
    403: {"model": ErrorResponse, "description": "Acceso denegado"},
    429: {"model": ErrorResponse, "description": "Límite de peticiones superado"},
}


@router.get(
    "/students/{student_id}/next-step",
    summary="Siguientes pasos recomendados con motivo",
    responses=ERRORS,
)
async def get_next_step(
    student_id: UUID,
    principal: PrincipalDep,
    controller: ProgressControllerDep,
) -> NextStepResponse:
    return await controller.get_next_step(principal, student_id)


@router.get(
    "/students/{student_id}/progress",
    summary="Dominio por tema, evolución semanal e historial",
    responses=ERRORS,
)
async def get_progress(
    student_id: UUID,
    principal: PrincipalDep,
    controller: ProgressControllerDep,
) -> ProgressResponse:
    return await controller.get_progress(principal, student_id)
