from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from conftest import MIGRATIONS, sql_statements
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.repositories.evaluation import (
    AttemptRepository,
    QuestionRepository,
    RubricRepository,
)
from app.schemas.rubric import validate_criteria

SEEDS = Path(__file__).resolve().parents[1] / "seeds"
STUDENT = UUID("33333333-3333-3333-3333-333333333331")
COURSE = UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")
INSTITUTION = UUID("11111111-1111-1111-1111-111111111111")
TOPIC = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1")
QUESTION = UUID("cccc0000-0000-0000-0000-000000000001")
RUBRIC = UUID("bbbb0000-0000-0000-0000-000000000001")


async def _seed(db_session: AsyncSession) -> UUID:
    for name in ("002_mastery_demo.sql", "004_rubrics_questions.sql"):
        for statement in sql_statements((SEEDS / name).read_text(encoding="utf-8")):
            await db_session.execute(text(statement))
    session_id = uuid4()
    await db_session.execute(
        text(
            "INSERT INTO sessions (id, student_id, course_id) "
            "VALUES (CAST(:id AS uuid), CAST(:s AS uuid), CAST(:c AS uuid))"
        ),
        {"id": str(session_id), "s": str(STUDENT), "c": str(COURSE)},
    )
    await db_session.commit()
    return session_id


@pytest.mark.integration
@pytest.mark.asyncio
async def test_seeds_and_repositories(db_session: AsyncSession) -> None:
    session_id = await _seed(db_session)
    rubrics = await RubricRepository(db_session).list_all()
    assert len(rubrics) == 2
    assert len(validate_criteria(rubrics[0].criteria)) == 2

    questions = await QuestionRepository(db_session).list_for_topic(TOPIC)
    assert len(questions) == 2
    assert any(q.id == QUESTION for q in questions)

    repo = AttemptRepository(db_session)
    created = await repo.create(
        student_id=STUDENT,
        topic_id=TOPIC,
        question_id=QUESTION,
        session_id=session_id,
        answer="WHERE",
        score=Decimal("8.50"),
        rubric_result=[{"nombre": "exactitud", "puntaje": 0.9}],
        feedback="Correcto, pero explica por qué.",
        error_type=None,
    )
    await db_session.commit()

    history = await repo.list_history(STUDENT, TOPIC)
    assert len(history) == 1
    assert history[0].id == created.id
    assert history[0].score == Decimal("8.50")
    assert await repo.count_for_question(STUDENT, QUESTION) == 1


@pytest.mark.integration
@pytest.mark.asyncio
async def test_constraints_and_history_index(db_session: AsyncSession) -> None:
    session_id = await _seed(db_session)
    with pytest.raises(IntegrityError):
        await db_session.execute(
            text(
                "INSERT INTO attempts (id, student_id, topic_id, question_id, session_id, "
                "answer, score, rubric_result) VALUES "
                "(CAST(:id AS uuid), CAST(:s AS uuid), CAST(:t AS uuid), CAST(:q AS uuid), "
                "CAST(:ses AS uuid), 'respuesta', 11, '[]'::jsonb)"
            ),
            {
                "id": str(uuid4()),
                "s": str(STUDENT),
                "t": str(TOPIC),
                "q": str(QUESTION),
                "ses": str(session_id),
            },
        )
        await db_session.flush()
    await db_session.rollback()

    result = await db_session.execute(
        text(
            "SELECT indexname FROM pg_indexes "
            "WHERE tablename = 'attempts' AND indexname = 'ix_attempts_student_topic'"
        )
    )
    assert result.scalar_one() == "ix_attempts_student_topic"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_0004_is_reversible(db_engine: AsyncEngine) -> None:
    schema = "cat30_" + uuid4().hex[:8]
    up = [
        statement
        for name in (
            "0001_auth_up.sql",
            "0002_rag_up.sql",
            "0003_mastery_up.sql",
            "0004_evaluation_up.sql",
        )
        for statement in sql_statements((MIGRATIONS / name).read_text(encoding="utf-8"))
    ]
    down = sql_statements(
        (MIGRATIONS / "0004_evaluation_down.sql").read_text(encoding="utf-8")
    )
    async with db_engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA {schema}"))
        await conn.execute(text(f"SET search_path TO {schema}, public"))
        for statement in up:
            await conn.execute(text(statement))
        present = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name IN "
                "('rubrics','questions','attempts')"
            ),
            {"schema": schema},
        )
        assert set(present.scalars()) == {"rubrics", "questions", "attempts"}
        for statement in down:
            await conn.execute(text(statement))
        gone = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name IN "
                "('rubrics','questions','attempts')"
            ),
            {"schema": schema},
        )
        assert gone.scalars().all() == []
        await conn.execute(text("SET search_path TO public"))
        await conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
