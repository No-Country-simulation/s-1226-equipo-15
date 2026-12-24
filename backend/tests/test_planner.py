from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from app.services.planner import PlannerService, StudentProfile, TopicProfile

T1 = UUID("11111111-1111-1111-1111-111111111111")
T2 = UUID("22222222-2222-2222-2222-222222222222")
T3 = UUID("33333333-3333-3333-3333-333333333333")
NOW = datetime(2026, 12, 24, tzinfo=UTC)


def test_new_student_starts_with_unblocked_topic() -> None:
    profile = StudentProfile(
        student_id=T1,
        now=NOW,
        topics=[
            TopicProfile(T1, "SELECT", 0.0, 0),
            TopicProfile(T2, "JOINs", 0.0, 0, prerequisite_ids=(T1,)),
        ],
    )
    steps = PlannerService().plan(profile)
    assert [s.title for s in steps] == ["SELECT"]
    assert steps[0].action == "avanzar"
    assert "sin prerrequisitos" in steps[0].reason


def test_weak_topic_with_recurrent_error_is_prioritized() -> None:
    profile = StudentProfile(
        student_id=T1,
        now=NOW,
        topics=[
            TopicProfile(T1, "SELECT", 0.9, 5),
            TopicProfile(T2, "JOINs", 0.4, 8, recurrent_errors=("join_sin_condicion",)),
        ],
    )
    steps = PlannerService().plan(profile)
    assert steps[0].title == "JOINs"
    assert steps[0].action == "reforzar"
    assert "40%" in steps[0].reason
    assert "join_sin_condicion" in steps[0].reason
    assert steps[1].action == "hacer_quiz"


def test_spaced_review_after_seven_days() -> None:
    profile = StudentProfile(
        student_id=T1,
        now=NOW,
        topics=[
            TopicProfile(
                T1, "SELECT", 0.85, 6, last_practiced_at=NOW - timedelta(days=10)
            )
        ],
    )
    steps = PlannerService().plan(profile)
    assert steps[0].action == "repasar"
    assert "hace 10 días" in steps[0].reason


def test_prerequisites_block_advancing() -> None:
    profile = StudentProfile(
        student_id=T1,
        now=NOW,
        topics=[
            TopicProfile(T1, "SELECT", 0.5, 3),
            TopicProfile(T2, "JOINs", 0.0, 0, prerequisite_ids=(T1,)),
        ],
    )
    steps = PlannerService().plan(profile)
    assert [s.title for s in steps] == ["SELECT"]


@pytest.mark.asyncio
async def test_llm_only_rewrites_reason_and_falls_back() -> None:
    class Stub:
        def __init__(self, raw: str) -> None:
            self.raw = raw

        async def generate(
            self, messages: object, *, response_format: object = None
        ) -> str:
            return self.raw

    profile = StudentProfile(
        student_id=T1, now=NOW, topics=[TopicProfile(T1, "SELECT", 0.3, 4)]
    )
    deterministic = PlannerService().plan(profile)[0]

    good = json.dumps(
        {"motivos": {"SELECT": "Refuerza SELECT con dos prácticas cortas."}}
    )
    improved = (await PlannerService(Stub(good)).rewrite_reasons([deterministic]))[0]
    assert improved.reason == "Refuerza SELECT con dos prácticas cortas."
    assert improved.action == deterministic.action
    assert improved.priority == deterministic.priority

    fallback = (await PlannerService(Stub("no json")).rewrite_reasons([deterministic]))[
        0
    ]
    assert fallback.reason == deterministic.reason


@pytest.mark.asyncio
async def test_multiweek_simulation_evolution() -> None:
    topic = TopicProfile(T1, "SELECT", 0.2, 2, last_practiced_at=NOW)
    for week in range(6):
        profile = StudentProfile(
            student_id=T1,
            now=NOW + timedelta(days=7 * week + 1),
            topics=[topic],
        )
        steps = PlannerService().plan(profile)
        assert len(steps) == 1
        if topic.level < 0.6:
            assert steps[0].action == "reforzar"
        elif topic.level >= 0.8:
            assert steps[0].action in ("hacer_quiz", "repasar")
        # Avanza de forma coherente tras practicar
        topic = TopicProfile(
            T1,
            "SELECT",
            min(1.0, round(topic.level + 0.15, 2)),
            topic.attempts_count + 2,
            last_practiced_at=NOW + timedelta(days=7 * week + 1),
        )


@pytest.mark.parametrize("level", [-0.1, 1.2])
def test_invalid_level(level: float) -> None:
    with pytest.raises(ValueError):
        PlannerService().plan(
            StudentProfile(student_id=T1, topics=[TopicProfile(T1, "X", level, 0)])
        )
