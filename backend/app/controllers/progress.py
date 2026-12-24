from __future__ import annotations

from uuid import UUID

from app.schemas.auth import Principal
from app.schemas.progress_api import (
    AttemptHistoryResponse,
    NextStepResponse,
    PlanStepResponse,
    ProgressResponse,
    TopicProgressResponse,
    WeekProgressResponse,
)
from app.services.progress import ProgressService


class ProgressController:
    def __init__(self, service: ProgressService) -> None:
        self._service = service

    async def get_next_step(
        self, principal: Principal, student_id: UUID
    ) -> NextStepResponse:
        steps = await self._service.next_step(principal, student_id)
        return NextStepResponse(
            steps=[
                PlanStepResponse(
                    topic_id=s.topic_id,
                    title=s.title,
                    action=s.action,
                    reason=s.reason,
                    priority=s.priority,
                )
                for s in steps
            ]
        )

    async def get_progress(
        self, principal: Principal, student_id: UUID
    ) -> ProgressResponse:
        report = await self._service.progress(principal, student_id)
        return ProgressResponse(
            student_id=report.student_id,
            topics=[TopicProgressResponse(**t.__dict__) for t in report.topics],
            weekly=[WeekProgressResponse(**w.__dict__) for w in report.weekly],
            recent_attempts=[
                AttemptHistoryResponse(**a.__dict__) for a in report.recent_attempts
            ],
            weakest_topics=[
                TopicProgressResponse(**t.__dict__) for t in report.weakest_topics
            ],
            next_steps=[
                PlanStepResponse(
                    topic_id=s.topic_id,
                    title=s.title,
                    action=s.action,
                    reason=s.reason,
                    priority=s.priority,
                )
                for s in report.next_steps
            ],
        )
