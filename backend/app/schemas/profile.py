from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class TopicMasteryView:
    topic_id: UUID
    title: str | None
    level: Decimal
    attempts_count: int


@dataclass(frozen=True)
class StudentProfile:
    student_id: UUID
    mastery: list[TopicMasteryView]
    recurrent_errors: dict[UUID, list[str]]
    last_activity_at: datetime | None


@dataclass(frozen=True)
class TopicNode:
    id: UUID
    parent_topic_id: UUID | None
    title: str
    position: int


@dataclass(frozen=True)
class TopicPage:
    items: list[TopicNode]
    total: int
    limit: int
    offset: int
