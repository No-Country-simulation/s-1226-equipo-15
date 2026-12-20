from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models._types import UuidType


class Session(Base):
    __tablename__ = "sessions"

    id: Mapped[UUID] = mapped_column(UuidType, primary_key=True, default=uuid4)
    student_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("students.id"), nullable=False, index=True
    )
    course_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("courses.id"), nullable=False
    )
    topic_id: Mapped[UUID | None] = mapped_column(UuidType, ForeignKey("topics.id"))
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="active"
    )  # active | ended | expired
    end_reason: Mapped[str | None] = mapped_column(String(30))
    last_activity_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
