from __future__ import annotations

from app.schemas.auth import Principal
from app.schemas.quiz_api import (
    AttemptCreateRequest,
    AttemptResponse,
    MasteryView,
    QuestionView,
    QuizCreateRequest,
    QuizResponse,
)
from app.services.quiz_flow import QuizFlowService


class QuizFlowController:
    def __init__(self, service: QuizFlowService) -> None:
        self._service = service

    async def create_quiz(
        self, principal: Principal, body: QuizCreateRequest
    ) -> QuizResponse:
        items = await self._service.create_quiz(
            principal, topic_id=body.topic_id, count=body.count
        )
        return QuizResponse(
            questions=[
                QuestionView(
                    id=item.id,
                    prompt=item.prompt,
                    type=item.type,
                    options=item.options,
                    difficulty=item.difficulty,
                    rubric_id=item.rubric_id,
                    source_ref=item.source_ref,
                )
                for item in items
            ]
        )

    async def submit_attempt(
        self, principal: Principal, body: AttemptCreateRequest
    ) -> AttemptResponse:
        outcome = await self._service.submit_attempt(
            principal,
            question_id=body.question_id,
            session_id=body.session_id,
            answer=body.answer,
            idempotency_key=body.idempotency_key,
        )
        return AttemptResponse(
            attempt_id=outcome.attempt_id,
            score=outcome.score,
            feedback=outcome.feedback,
            justificacion=outcome.justificacion,
            error_type=outcome.error_type,
            mastery=MasteryView(
                topic_id=outcome.topic_id,
                level=outcome.level,
                attempts_count=outcome.attempts_count,
            ),
        )
