from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models._types import UuidType


class Resource(Base):
    """Recurso subido por un docente (D16), reducido a lo que necesita RAG.

    `teacher_id` y `group_id` se guardan sin FK hasta que existan esas tablas.
    """

    __tablename__ = "resources"

    id: Mapped[UUID] = mapped_column(UuidType, primary_key=True, default=uuid4)
    institution_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("institutions.id"), nullable=False
    )
    topic_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("topics.id"), nullable=False
    )
    teacher_id: Mapped[UUID | None] = mapped_column(UuidType)
    group_id: Mapped[UUID | None] = mapped_column(UuidType)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    file_name: Mapped[str | None] = mapped_column(String(255))
    file_type: Mapped[str | None] = mapped_column(String(20))
    size_bytes: Mapped[int | None] = mapped_column(Integer)
    storage_uri: Mapped[str | None] = mapped_column(String(500))
    visible_to_students: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String(20), default="uploaded")
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
