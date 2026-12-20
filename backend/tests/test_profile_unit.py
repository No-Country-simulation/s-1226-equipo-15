from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from app.core.errors import ForbiddenError
from app.schemas.auth import Principal
from app.schemas.mastery import MasteryRecord
from app.schemas.profile import TopicPage
from app.services.mastery import ErrorIntento
from app.services.profile import ProfileService

STUDENT = UUID("11111111-1111-1111-1111-111111111111")
OTHER = UUID("22222222-2222-2222-2222-222222222222")
TOPIC = UUID("33333333-3333-3333-3333-333333333333")
COURSE = UUID("44444444-4444-4444-4444-444444444444")
INST = UUID("55555555-5555-5555-5555-555555555555")
NOW = datetime.now(UTC)


class MasteryStub:
    async def list_for_student(self, student_id: UUID) -> list[MasteryRecord]:
        return [
            MasteryRecord(
                student_id=student_id,
                topic_id=TOPIC,
                level=Decimal("0.75"),
                attempts_count=3,
                updated_at=NOW,
            )
        ]


class ErrorsStub:
    async def list_errors_for_student(self, student_id: UUID) -> list[ErrorIntento]:
        return [
            ErrorIntento(TOPIC, "join_sin_condicion"),
            ErrorIntento(TOPIC, "join_sin_condicion"),
        ]


class ActivityStub:
    async def last_activity_for(self, student_id: UUID) -> datetime | None:
        return NOW


class CoursesStub:
    def __init__(self, owns: bool = True) -> None:
        self.owns = owns

    async def belongs_to_institution(
        self, course_id: UUID, institution_id: UUID
    ) -> bool:
        return self.owns


class TopicsStub:
    async def titles_for(self, topic_ids: list[UUID]) -> dict[UUID, str]:
        return {TOPIC: "JOINs"}

    async def list_for_course(
        self, course_id: UUID, limit: int, offset: int
    ) -> TopicPage:
        return TopicPage(items=[], total=5, limit=limit, offset=offset)


def make_service(courses: CoursesStub | None = None) -> ProfileService:
    return ProfileService(
        MasteryStub(),
        ErrorsStub(),
        ActivityStub(),
        courses or CoursesStub(),
        TopicsStub(),
    )


@pytest.mark.asyncio
async def test_profile_isolation() -> None:
    service = make_service()
    principal = Principal(institution_id=INST, student_id=STUDENT, api_key_id=uuid4())
    with pytest.raises(ForbiddenError):
        await service.get_profile(OTHER, principal)


@pytest.mark.asyncio
async def test_profile_assembly() -> None:
    service = make_service()
    principal = Principal(institution_id=INST, student_id=STUDENT, api_key_id=uuid4())
    profile = await service.get_profile(STUDENT, principal)

    assert profile.mastery[0].title == "JOINs"
    assert profile.mastery[0].level == Decimal("0.75")
    assert profile.recurrent_errors == {TOPIC: ["join_sin_condicion"]}
    assert profile.last_activity_at == NOW


@pytest.mark.asyncio
async def test_topics_require_course_of_institution() -> None:
    service = make_service(CoursesStub(owns=False))
    with pytest.raises(ForbiddenError):
        await service.get_topics(COURSE, INST, 20, 0)


@pytest.mark.asyncio
async def test_topics_pagination_is_passed_through() -> None:
    page = await make_service().get_topics(COURSE, INST, 3, 6)
    assert (page.limit, page.offset, page.total) == (3, 6, 5)
