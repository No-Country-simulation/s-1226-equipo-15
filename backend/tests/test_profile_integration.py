from __future__ import annotations

from pathlib import Path
from uuid import UUID, uuid4

import pytest
from conftest import MIGRATIONS, sql_statements
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.config import Settings
from app.main import create_app
from app.repositories.attempts import AttemptRepository
from app.repositories.mastery import MasteryRepository
from app.repositories.study_sessions import StudySessionRepository
from app.repositories.topics import CourseRepository, TopicRepository
from app.schemas.auth import Principal
from app.services.profile import ProfileService

SEEDS = Path(__file__).resolve().parents[1] / "seeds"
STUDENT = UUID("33333333-3333-3333-3333-333333333331")
OTHER = UUID("33333333-3333-3333-3333-333333333332")
INST = UUID("11111111-1111-1111-1111-111111111111")
COURSE = UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")


def make_service(session: AsyncSession) -> ProfileService:
    return ProfileService(
        MasteryRepository(session),
        AttemptRepository(session),
        StudySessionRepository(session),
        CourseRepository(session),
        TopicRepository(session),
    )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_profile_with_real_rows(db_session: AsyncSession) -> None:
    for name in ("002_mastery_demo.sql", "003_attempts_demo.sql"):
        for statement in sql_statements((SEEDS / name).read_text(encoding="utf-8")):
            await db_session.execute(text(statement))
    await db_session.execute(
        text(
            "INSERT INTO sessions (id, student_id, course_id, last_activity_at) "
            "VALUES (CAST(:id AS uuid), CAST(:s AS uuid), CAST(:c AS uuid), now())"
        ),
        {"id": str(uuid4()), "s": str(STUDENT), "c": str(COURSE)},
    )
    await db_session.commit()

    principal = Principal(institution_id=INST, student_id=STUDENT, api_key_id=uuid4())
    profile = await make_service(db_session).get_profile(STUDENT, principal)

    assert len(profile.mastery) == 2
    assert any(item.title == "JOINs" for item in profile.mastery)
    assert profile.recurrent_errors
    assert profile.last_activity_at is not None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_topics_order_and_pagination(db_session: AsyncSession) -> None:
    for statement in sql_statements(
        (SEEDS / "002_mastery_demo.sql").read_text(encoding="utf-8")
    ):
        await db_session.execute(text(statement))
    await db_session.commit()

    service = make_service(db_session)
    page = await service.get_topics(COURSE, INST, limit=2, offset=0)
    assert [item.position for item in page.items] == [1, 2]
    assert page.total == 3

    page2 = await service.get_topics(COURSE, INST, limit=2, offset=2)
    assert [item.position for item in page2.items] == [3]


@pytest.mark.integration
@pytest.mark.asyncio
async def test_openapi_exposes_profile_routes() -> None:
    app = create_app(
        Settings(database_url="postgresql+asyncpg://test:test@localhost/test")
    )
    paths = app.openapi()["paths"]
    assert "/api/students/{student_id}/profile" in paths
    assert "/api/courses/{course_id}/topics" in paths


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_0004_is_reversible(db_engine: AsyncEngine) -> None:
    schema = "cat28_" + uuid4().hex[:8]
    up = [
        statement
        for name in (
            "0001_auth_up.sql",
            "0002_rag_up.sql",
            "0003_mastery_up.sql",
            "0004_attempts_up.sql",
        )
        for statement in sql_statements((MIGRATIONS / name).read_text(encoding="utf-8"))
    ]
    down = sql_statements(
        (MIGRATIONS / "0004_attempts_down.sql").read_text(encoding="utf-8")
    )

    async with db_engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA {schema}"))
        await conn.execute(text(f"SET search_path TO {schema}"))
        for statement in up:
            await conn.execute(text(statement))
        present = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'attempts'"
            ),
            {"schema": schema},
        )
        assert present.scalar_one() == "attempts"
        for statement in down:
            await conn.execute(text(statement))
        gone = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'attempts'"
            ),
            {"schema": schema},
        )
        assert gone.scalar_one_or_none() is None
        await conn.execute(text("SET search_path TO public"))
        await conn.execute(text(f"DROP SCHEMA {schema}"))
