from __future__ import annotations

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel


class TopicProgressResponse(BaseModel):
    topic_id: UUID
    title: str
    position: int
    level: float
    attempts_count: int


class AttemptHistoryResponse(BaseModel):
    id: UUID
    topic_id: UUID
    score: float
    error_type: str | None
    created_at: datetime


class WeekProgressResponse(BaseModel):
    week: date
    avg_score: float
    attempts: int


class PlanStepResponse(BaseModel):
    topic_id: UUID
    title: str
    action: str
    reason: str
    priority: float


class NextStepResponse(BaseModel):
    steps: list[PlanStepResponse]


class ProgressResponse(BaseModel):
    student_id: UUID
    topics: list[TopicProgressResponse]
    weekly: list[WeekProgressResponse]
    recent_attempts: list[AttemptHistoryResponse]
    weakest_topics: list[TopicProgressResponse]
    next_steps: list[PlanStepResponse]
