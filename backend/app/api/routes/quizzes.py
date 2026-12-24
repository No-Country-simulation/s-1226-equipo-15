from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import PrincipalDep, QuizFlowControllerDep
from app.schemas.errors import ErrorResponse
from app.schemas.quiz_api import (
    AttemptCreateRequest,
    AttemptResponse,
    QuizCreateRequest,
    QuizResponse,
)

router = APIRouter(tags=["quizzes"])

ERRORS: dict[int | str, dict[str, object]] = {
    401: {"model": ErrorResponse, "description": "Clave ausente o inválida"},
    403: {"model": ErrorResponse, "description": "Acceso denegado"},
    422: {"model": ErrorResponse, "description": "Entrada inválida o sin material"},
    429: {"model": ErrorResponse, "description": "Límite de peticiones superado"},
}


@router.post(
    "/quizzes",
    summary="Genera un quiz adaptado al dominio del estudiante",
    status_code=201,
    responses=ERRORS,
)
async def create_quiz(
    principal: PrincipalDep,
    body: QuizCreateRequest,
    controller: QuizFlowControllerDep,
) -> QuizResponse:
    return await controller.create_quiz(principal, body)


@router.post(
    "/attempts",
    summary="Corrige un intento, lo guarda y actualiza el dominio",
    status_code=201,
    responses=ERRORS,
)
async def submit_attempt(
    principal: PrincipalDep,
    body: AttemptCreateRequest,
    controller: QuizFlowControllerDep,
) -> AttemptResponse:
    return await controller.submit_attempt(principal, body)
