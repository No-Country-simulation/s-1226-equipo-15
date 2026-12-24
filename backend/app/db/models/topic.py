from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models._types import UuidType
from app.db.models.course import Course


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[UUID] = mapped_column(UuidType, primary_key=True, default=uuid4)
    course_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("courses.id"), nullable=False
    )
    course: Mapped[Course] = relationship()
    parent_topic_id: Mapped[UUID | None] = mapped_column(
        UuidType, ForeignKey("topics.id")
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
