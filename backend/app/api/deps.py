from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.api_keys import ApiKeyController
from app.controllers.health import HealthController
from app.controllers.progress import ProgressController
from app.controllers.quiz_flow import QuizFlowController
from app.core.config import Settings
from app.core.llm import create_text_generator
from app.core.rate_limit import RedisRateLimiter
from app.core.security import extract_bearer_token
from app.repositories.auth import ApiKeyRepository, StudentRepository
from app.repositories.health import HealthRepository
from app.repositories.progress import ProgressRepository
from app.schemas.auth import ApiKeyPrincipal, Principal
from app.services.auth import AuthService
from app.services.health import HealthService
from app.services.progress import ProgressService
from app.services.quiz_flow import QuizFlowService


def get_app_settings(request: Request) -> Settings:
    return request.app.state.settings  # type: ignore[no-any-return]


async def get_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    async with request.app.state.session_factory() as session:
        yield session


SettingsDep = Annotated[Settings, Depends(get_app_settings)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]


def get_health_repository(session: SessionDep) -> HealthRepository:
    return HealthRepository(session)


def get_health_service(
    repository: Annotated[HealthRepository, Depends(get_health_repository)],
    settings: SettingsDep,
) -> HealthService:
    return HealthService(repository, settings.health_db_timeout_seconds)


def get_health_controller(
    service: Annotated[HealthService, Depends(get_health_service)],
    settings: SettingsDep,
) -> HealthController:
    return HealthController(service, settings)


def get_api_key_repository(session: SessionDep) -> ApiKeyRepository:
    return ApiKeyRepository(session)


def get_student_repository(session: SessionDep) -> StudentRepository:
    return StudentRepository(session)


def get_rate_limiter(request: Request) -> RedisRateLimiter:
    return request.app.state.rate_limiter  # type: ignore[no-any-return]


def get_auth_service(
    keys: Annotated[ApiKeyRepository, Depends(get_api_key_repository)],
    students: Annotated[StudentRepository, Depends(get_student_repository)],
    limiter: Annotated[RedisRateLimiter, Depends(get_rate_limiter)],
) -> AuthService:
    return AuthService(keys, students, limiter)


async def get_current_principal(
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
    settings: SettingsDep,
) -> Principal:
    return await service.authenticate(
        extract_bearer_token(request.headers.get("Authorization")),
        request.headers.get(settings.student_id_header),
    )


async def get_admin_principal(
    request: Request,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> ApiKeyPrincipal:
    return await service.authenticate_institution(
        extract_bearer_token(request.headers.get("Authorization"))
    )


def get_api_key_controller(
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> ApiKeyController:
    return ApiKeyController(service)


def get_quiz_flow_service(
    session: SessionDep, settings: SettingsDep
) -> QuizFlowService:
    return QuizFlowService(session, generator=create_text_generator(settings))


def get_quiz_flow_controller(
    service: Annotated[QuizFlowService, Depends(get_quiz_flow_service)],
) -> QuizFlowController:
    return QuizFlowController(service)


def get_progress_service(session: SessionDep) -> ProgressService:
    return ProgressService(ProgressRepository(session))


def get_progress_controller(
    service: Annotated[ProgressService, Depends(get_progress_service)],
) -> ProgressController:
    return ProgressController(service)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
QuizFlowControllerDep = Annotated[QuizFlowController, Depends(get_quiz_flow_controller)]
ProgressControllerDep = Annotated[ProgressController, Depends(get_progress_controller)]
PrincipalDep = Annotated[Principal, Depends(get_current_principal)]
AdminPrincipalDep = Annotated[ApiKeyPrincipal, Depends(get_admin_principal)]
ApiKeyControllerDep = Annotated[ApiKeyController, Depends(get_api_key_controller)]
