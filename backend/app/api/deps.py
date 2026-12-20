from __future__ import annotations

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.api_keys import ApiKeyController
from app.controllers.health import HealthController
from app.controllers.profile import ProfileController
from app.core.config import Settings
from app.core.rate_limit import RedisRateLimiter
from app.core.security import extract_bearer_token
from app.repositories.attempts import AttemptRepository
from app.repositories.auth import ApiKeyRepository, StudentRepository
from app.repositories.health import HealthRepository
from app.repositories.mastery import MasteryRepository
from app.repositories.study_sessions import StudySessionRepository
from app.repositories.topics import CourseRepository, TopicRepository
from app.schemas.auth import ApiKeyPrincipal, Principal
from app.services.auth import AuthService
from app.services.health import HealthService
from app.services.profile import ProfileService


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


def get_mastery_repository(session: SessionDep) -> MasteryRepository:
    return MasteryRepository(session)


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


def get_attempt_repository(session: SessionDep) -> AttemptRepository:
    return AttemptRepository(session)


def get_course_repository(session: SessionDep) -> CourseRepository:
    return CourseRepository(session)


def get_topic_repository(session: SessionDep) -> TopicRepository:
    return TopicRepository(session)


def get_study_session_repository(session: SessionDep) -> StudySessionRepository:
    return StudySessionRepository(session)


def get_profile_service(
    mastery: Annotated[MasteryRepository, Depends(get_mastery_repository)],
    attempts: Annotated[AttemptRepository, Depends(get_attempt_repository)],
    activity: Annotated[StudySessionRepository, Depends(get_study_session_repository)],
    courses: Annotated[CourseRepository, Depends(get_course_repository)],
    topics: Annotated[TopicRepository, Depends(get_topic_repository)],
) -> ProfileService:
    return ProfileService(mastery, attempts, activity, courses, topics)


def get_profile_controller(
    service: Annotated[ProfileService, Depends(get_profile_service)],
) -> ProfileController:
    return ProfileController(service)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
PrincipalDep = Annotated[Principal, Depends(get_current_principal)]
ProfileControllerDep = Annotated[ProfileController, Depends(get_profile_controller)]
AdminPrincipalDep = Annotated[ApiKeyPrincipal, Depends(get_admin_principal)]
ApiKeyControllerDep = Annotated[ApiKeyController, Depends(get_api_key_controller)]
