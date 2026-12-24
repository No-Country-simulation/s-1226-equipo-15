from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from app.core.errors import ForbiddenError
from app.repositories.progress import AttemptRow, MasteryTopicRow, WeekPoint
from app.schemas.auth import Principal
from app.services.progress import ProgressService

STUDENT = UUID("11111111-1111-1111-1111-111111111111")
OTHER = UUID("22222222-2222-2222-2222-222222222222")
INST = UUID("33333333-3333-3333-3333-333333333333")
TOPIC = UUID("44444444-4444-4444-4444-444444444444")


class StubRepo:
    async def mastery_for(self, student_id: UUID) -> list[MasteryTopicRow]:
        return [
            MasteryTopicRow(
                topic_id=TOPIC,
                title="JOINs",
                position=1,
                parent_topic_id=None,
                level=Decimal("0.40"),
                attempts_count=4,
                updated_at=datetime.now(UTC),
            )
        ]

    async def attempts_for(self, student_id: UUID, limit: int = 50) -> list[AttemptRow]:
        now = datetime.now(UTC)
        return [
            AttemptRow(uuid4(), TOPIC, Decimal("4.0"), "join_sin_condicion", now),
            AttemptRow(uuid4(), TOPIC, Decimal("5.0"), "join_sin_condicion", now),
        ]

    async def weekly_evolution(
        self, student_id: UUID, weeks: int = 4
    ) -> list[WeekPoint]:
        return [WeekPoint(datetime.now(UTC).date(), 4.5, 2)]


def principal() -> Principal:
    return Principal(institution_id=INST, student_id=STUDENT, api_key_id=uuid4())


@pytest.mark.asyncio
async def test_isolation_blocks_other_student() -> None:
    service = ProgressService(StubRepo())
    with pytest.raises(ForbiddenError):
        await service.next_step(principal(), OTHER)
    with pytest.raises(ForbiddenError):
        await service.progress(principal(), OTHER)


@pytest.mark.asyncio
async def test_next_step_prioritizes_recurrent_error() -> None:
    steps = await ProgressService(StubRepo()).next_step(principal(), STUDENT)
    assert len(steps) == 1
    assert steps[0].action == "reforzar"
    assert "join_sin_condicion" in steps[0].reason


@pytest.mark.asyncio
async def test_progress_aggregates_all_sections() -> None:
    report = await ProgressService(StubRepo()).progress(principal(), STUDENT)
    assert report.student_id == STUDENT
    assert len(report.topics) == 1
    assert report.topics[0].level == pytest.approx(0.4)
    assert len(report.recent_attempts) == 2
    assert len(report.weekly) == 1
    assert [t.topic_id for t in report.weakest_topics] == [TOPIC]
    assert report.next_steps[0].action == "reforzar"
