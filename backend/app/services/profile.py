from __future__ import annotations

from datetime import datetime
from typing import Protocol, runtime_checkable
from uuid import UUID

from app.core.errors import ForbiddenError
from app.schemas.auth import Principal
from app.schemas.mastery import MasteryRecord
from app.schemas.profile import StudentProfile, TopicMasteryView, TopicPage
from app.services.mastery import ErrorIntento, detectar_errores_recurrentes


@runtime_checkable
class MasteryStore(Protocol):
    async def list_for_student(self, student_id: UUID) -> list[MasteryRecord]: ...


@runtime_checkable
class ErrorStore(Protocol):
    async def list_errors_for_student(self, student_id: UUID) -> list[ErrorIntento]: ...


@runtime_checkable
class ActivityStore(Protocol):
    async def last_activity_for(self, student_id: UUID) -> datetime | None: ...


@runtime_checkable
class CourseStore(Protocol):
    async def belongs_to_institution(
        self, course_id: UUID, institution_id: UUID
    ) -> bool: ...


@runtime_checkable
class TopicStore(Protocol):
    async def list_for_course(
        self, course_id: UUID, limit: int, offset: int
    ) -> TopicPage: ...

    async def titles_for(self, topic_ids: list[UUID]) -> dict[UUID, str]: ...


class ProfileService:
    """Perfil y temario. Sin FastAPI: reutilizable por el servidor MCP."""

    def __init__(
        self,
        mastery: MasteryStore,
        errors: ErrorStore,
        activity: ActivityStore,
        courses: CourseStore,
        topics: TopicStore,
    ) -> None:
        self._mastery = mastery
        self._errors = errors
        self._activity = activity
        self._courses = courses
        self._topics = topics

    async def get_profile(
        self, student_id: UUID, principal: Principal
    ) -> StudentProfile:
        if student_id != principal.student_id:
            raise ForbiddenError("Un estudiante solo puede ver su propio perfil.")

        mastery = await self._mastery.list_for_student(student_id)
        titles = await self._topics.titles_for([row.topic_id for row in mastery])
        views = [
            TopicMasteryView(
                topic_id=row.topic_id,
                title=titles.get(row.topic_id),
                level=row.level,
                attempts_count=row.attempts_count,
            )
            for row in mastery
        ]
        recurrentes = detectar_errores_recurrentes(
            await self._errors.list_errors_for_student(student_id)
        )
        return StudentProfile(
            student_id=student_id,
            mastery=views,
            recurrent_errors=recurrentes,
            last_activity_at=await self._activity.last_activity_for(student_id),
        )

    async def get_topics(
        self, course_id: UUID, institution_id: UUID, limit: int, offset: int
    ) -> TopicPage:
        if not await self._courses.belongs_to_institution(course_id, institution_id):
            raise ForbiddenError("El curso no pertenece a la institución de la clave.")
        return await self._topics.list_for_course(course_id, limit, offset)
