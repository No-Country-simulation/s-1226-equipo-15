from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models._types import UuidType


class Mastery(Base):
    """Dominio de un estudiante por tema (D10 y D14)."""

    __tablename__ = "mastery"
    __table_args__ = (
        CheckConstraint("level >= 0 AND level <= 1", name="ck_mastery_level_range"),
        CheckConstraint("attempts_count >= 0", name="ck_mastery_attempts_nonnegative"),
    )

    student_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("students.id", ondelete="CASCADE"), primary_key=True
    )
    topic_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("topics.id", ondelete="CASCADE"), primary_key=True
    )
    level: Mapped[Decimal] = mapped_column(
        Numeric(5, 4), nullable=False, default=Decimal(0)
    )
    attempts_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
