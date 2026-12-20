from __future__ import annotations

from uuid import UUID

from app.schemas.auth import Principal
from app.schemas.profile import TopicPage
from app.schemas.profile_responses import (
    StudentProfileResponse,
    TopicMasteryResponse,
    TopicNodeResponse,
    TopicPageResponse,
)
from app.services.profile import ProfileService


class ProfileController:
    """Traduce el servicio a respuestas HTTP. Sin reglas de negocio."""

    def __init__(self, service: ProfileService) -> None:
        self._service = service

    async def get_profile(
        self, student_id: UUID, principal: Principal
    ) -> StudentProfileResponse:
        profile = await self._service.get_profile(student_id, principal)
        return StudentProfileResponse(
            student_id=profile.student_id,
            mastery=[
                TopicMasteryResponse(
                    topic_id=item.topic_id,
                    title=item.title,
                    level=item.level,
                    attempts_count=item.attempts_count,
                )
                for item in profile.mastery
            ],
            recurrent_errors={
                str(topic_id): tipos
                for topic_id, tipos in profile.recurrent_errors.items()
            },
            last_activity_at=profile.last_activity_at,
        )

    async def get_topics(
        self, course_id: UUID, institution_id: UUID, limit: int, offset: int
    ) -> TopicPageResponse:
        page: TopicPage = await self._service.get_topics(
            course_id, institution_id, limit, offset
        )
        return TopicPageResponse(
            items=[
                TopicNodeResponse(
                    id=item.id,
                    parent_topic_id=item.parent_topic_id,
                    title=item.title,
                    position=item.position,
                )
                for item in page.items
            ],
            total=page.total,
            limit=page.limit,
            offset=page.offset,
        )
