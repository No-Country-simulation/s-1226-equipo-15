from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class TopicMasteryResponse(BaseModel):
    topic_id: UUID
    title: str | None
    level: Decimal
    attempts_count: int


class StudentProfileResponse(BaseModel):
    student_id: UUID
    mastery: list[TopicMasteryResponse]
    recurrent_errors: dict[str, list[str]]
    last_activity_at: datetime | None


class TopicNodeResponse(BaseModel):
    id: UUID
    parent_topic_id: UUID | None
    title: str
    position: int


class TopicPageResponse(BaseModel):
    items: list[TopicNodeResponse]
    total: int
    limit: int
    offset: int
