from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api.deps import PrincipalDep, ProfileControllerDep, SettingsDep
from app.core.errors import AppError
from app.schemas.errors import ErrorResponse
from app.schemas.profile_responses import StudentProfileResponse, TopicPageResponse

router = APIRouter(prefix="/api", tags=["profile"])

ERRORS: dict[int | str, dict[str, object]] = {
    401: {"model": ErrorResponse, "description": "Clave ausente o inválida"},
    403: {"model": ErrorResponse, "description": "Acceso denegado"},
    429: {"model": ErrorResponse, "description": "Límite de peticiones superado"},
}


@router.get(
    "/students/{student_id}/profile",
    summary="Perfil de dominio del estudiante autenticado",
    responses=ERRORS,
)
async def get_profile(
    student_id: UUID,
    principal: PrincipalDep,
    controller: ProfileControllerDep,
) -> StudentProfileResponse:
    return await controller.get_profile(student_id, principal)


@router.get(
    "/courses/{course_id}/topics",
    summary="Temario ordenado con dependencias",
    responses=ERRORS,
)
async def get_topics(
    course_id: UUID,
    principal: PrincipalDep,
    controller: ProfileControllerDep,
    settings: SettingsDep,
    limit: Annotated[int | None, Query(ge=1)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> TopicPageResponse:
    resolved = limit or settings.topics_default_limit
    if resolved > settings.topics_max_limit:
        raise AppError(
            f"limit no puede superar {settings.topics_max_limit}",
            code="validation_error",
            status_code=422,
        )
    return await controller.get_topics(
        course_id, principal.institution_id, resolved, offset
    )
