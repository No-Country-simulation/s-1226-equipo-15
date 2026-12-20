from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.embeddings import EMBEDDING_DIM
from app.db.base import Base
from app.db.models._types import UuidType


class ContentChunk(Base):
    __tablename__ = "content_chunks"

    id: Mapped[UUID] = mapped_column(UuidType, primary_key=True, default=uuid4)
    topic_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("topics.id"), nullable=False, index=True
    )
    resource_id: Mapped[UUID | None] = mapped_column(
        UuidType, ForeignKey("resources.id"), nullable=True, index=True
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(
        Vector(EMBEDDING_DIM), nullable=False
    )
    source_ref: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
