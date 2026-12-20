from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RetrievedChunk:
    id: UUID
    topic_id: UUID
    text: str
    source_ref: str | None
    distance: float
