from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.db.models._types import UuidType


class Attempt(Base):
    """Intento corregido: puntaje 0–10 (D14) y justificación por criterio."""

    __tablename__ = "attempts"
    __table_args__ = (
        CheckConstraint("score >= 0 AND score <= 10", name="ck_attempts_score_range"),
    )

    id: Mapped[UUID] = mapped_column(UuidType, primary_key=True, default=uuid4)
    student_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    topic_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("topics.id", ondelete="CASCADE"), nullable=False
    )
    question_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("questions.id", ondelete="RESTRICT"), nullable=False
    )
    session_id: Mapped[UUID] = mapped_column(
        UuidType, ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False
    )
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    feedback: Mapped[str | None] = mapped_column(Text)
    rubric_result: Mapped[list[object]] = mapped_column(JSON, nullable=False)
    error_type: Mapped[str | None] = mapped_column(String(80))
    idempotency_key: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    reviewed_by: Mapped[UUID | None] = mapped_column(UuidType)
    reviewed_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
