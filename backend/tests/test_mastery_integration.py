from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from conftest import MIGRATIONS, sql_statements
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.repositories.mastery import MasteryRepository

SEEDS = Path(__file__).resolve().parents[1] / "seeds"
INSTITUTION = UUID("eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee")
STUDENT = UUID("ffffffff-ffff-ffff-ffff-ffffffffffff")
COURSE = UUID("dddddddd-dddd-dddd-dddd-dddddddddddd")
TOPIC = UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")
STUDENT_SEED = UUID("33333333-3333-3333-3333-333333333331")
TOPIC_SEED = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1")


async def _seed_base(session: AsyncSession) -> None:
    await session.execute(
        text("INSERT INTO institutions (id, name) VALUES (CAST(:id AS uuid), 'demo')"),
        {"id": str(INSTITUTION)},
    )
    await session.execute(
        text(
            "INSERT INTO students (id, institution_id, student_code, name, email) "
            "VALUES (CAST(:id AS uuid), CAST(:inst AS uuid), 'IT-M1', 'demo', 'm1@sintetico.edu')"
        ),
        {"id": str(STUDENT), "inst": str(INSTITUTION)},
    )
    await session.execute(
        text(
            "INSERT INTO courses (id, institution_id, title, description) "
            "VALUES (CAST(:id AS uuid), CAST(:inst AS uuid), 'SQL', 'demo')"
        ),
        {"id": str(COURSE), "inst": str(INSTITUTION)},
    )
    await session.execute(
        text(
            "INSERT INTO topics (id, course_id, title, position) "
            "VALUES (CAST(:id AS uuid), CAST(:course AS uuid), 'SELECT', 1)"
        ),
        {"id": str(TOPIC), "course": str(COURSE)},
    )
    await session.commit()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mastery_constraints_and_repository(db_session: AsyncSession) -> None:
    await _seed_base(db_session)
    repo = MasteryRepository(db_session)
    await db_session.execute(
        text(
            "INSERT INTO mastery (student_id, topic_id, level, attempts_count) "
            "VALUES (CAST(:s AS uuid), CAST(:t AS uuid), 0.75, 4)"
        ),
        {"s": str(STUDENT), "t": str(TOPIC)},
    )
    await db_session.commit()

    record = await repo.get(STUDENT, TOPIC)
    assert record is not None
    assert record.level == Decimal("0.7500")
    assert len(await repo.list_for_student(STUDENT)) == 1

    with pytest.raises(IntegrityError):
        await db_session.execute(
            text(
                "INSERT INTO mastery (student_id, topic_id, level) "
                "VALUES (CAST(:s AS uuid), CAST(:t AS uuid), 0.5)"
            ),
            {"s": str(STUDENT), "t": str(TOPIC)},
        )
        await db_session.flush()
    await db_session.rollback()

    with pytest.raises(IntegrityError):
        await db_session.execute(
            text(
                "INSERT INTO mastery (student_id, topic_id, level) "
                "VALUES (CAST(:s AS uuid), CAST(:t AS uuid), 1.5)"
            ),
            {"s": str(STUDENT), "t": str(uuid4())},
        )
        await db_session.flush()
    await db_session.rollback()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_index_by_student_exists(db_session: AsyncSession) -> None:
    result = await db_session.execute(
        text(
            "SELECT indexname FROM pg_indexes "
            "WHERE tablename = 'mastery' AND indexname = 'ix_mastery_student_id'"
        )
    )
    assert result.scalar_one() == "ix_mastery_student_id"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_synthetic_seed_has_varied_profiles(db_session: AsyncSession) -> None:
    for statement in sql_statements(
        (SEEDS / "002_mastery_demo.sql").read_text(encoding="utf-8")
    ):
        await db_session.execute(text(statement))
    await db_session.commit()

    result = await db_session.execute(
        text(
            "SELECT count(*) AS total, min(level) AS lowest, max(level) AS highest "
            "FROM mastery"
        )
    )
    row = result.one()
    assert row.total >= 8
    assert Decimal(str(row.lowest)) < Decimal("0.5")
    assert Decimal(str(row.highest)) >= Decimal("0.8")

    repo = MasteryRepository(db_session)
    profile = await repo.get(STUDENT_SEED, TOPIC_SEED)
    assert profile is not None
    assert profile.level == Decimal("0.9200")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_0003_is_reversible(db_engine: AsyncEngine) -> None:
    schema = "cat26_" + uuid4().hex[:8]
    up = [
        statement
        for name in ("0001_auth_up.sql", "0002_rag_up.sql", "0003_mastery_up.sql")
        for statement in sql_statements((MIGRATIONS / name).read_text(encoding="utf-8"))
    ]
    down = sql_statements(
        (MIGRATIONS / "0003_mastery_down.sql").read_text(encoding="utf-8")
    )

    async with db_engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA {schema}"))
        await conn.execute(text(f"SET search_path TO {schema}, public"))
        for statement in up:
            await conn.execute(text(statement))
        present = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'mastery'"
            ),
            {"schema": schema},
        )
        assert present.scalar_one() == "mastery"

        for statement in down:
            await conn.execute(text(statement))
        gone = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'mastery'"
            ),
            {"schema": schema},
        )
        assert gone.scalar_one_or_none() is None
        await conn.execute(text("SET search_path TO public"))
        await conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
