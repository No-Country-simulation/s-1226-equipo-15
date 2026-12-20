from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID


@dataclass(frozen=True)
class MasteryRecord:
    student_id: UUID
    topic_id: UUID
    level: Decimal
    attempts_count: int
    updated_at: datetime
