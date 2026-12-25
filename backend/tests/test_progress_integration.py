from __future__ import annotations

import time
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from conftest import sql_statements
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import ForbiddenError
from app.main import create_app
from app.repositories.progress import ProgressRepository
from app.schemas.auth import Principal
from app.services.progress import ProgressService

SEEDS = Path(__file__).resolve().parents[1] / "seeds"
STUDENT = UUID("33333333-3333-3333-3333-333333333331")
OTHER = UUID("33333333-3333-3333-3333-333333333332")
INST = UUID("11111111-1111-1111-1111-111111111111")
TOPIC = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3")
COURSE = UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")
RUBRIC = UUID("bbbb0000-0000-0000-0000-000000000002")
QUESTION = UUID("cccc0000-0000-0000-0000-000000000005")


@pytest.mark.integration
@pytest.mark.asyncio
async def test_progress_and_next_step_with_real_rows(db_session: AsyncSession) -> None:
    for statement in sql_statements(
        (SEEDS / "002_mastery_demo.sql").read_text(encoding="utf-8")
    ):
        await db_session.execute(text(statement))
    await db_session.execute(
        text(
            "INSERT INTO rubrics (id, criteria) "
            "VALUES (CAST(:r AS uuid), '[]'::jsonb) ON CONFLICT (id) DO NOTHING"
        ),
        {"r": str(RUBRIC)},
    )
    await db_session.execute(
        text(
            "INSERT INTO questions (id, topic_id, rubric_id, type, prompt) "
            "VALUES (CAST(:q AS uuid), CAST(:t AS uuid), CAST(:r AS uuid), "
            "'short_answer', 'Escribe un INNER JOIN') ON CONFLICT (id) DO NOTHING"
        ),
        {"q": str(QUESTION), "t": str(TOPIC), "r": str(RUBRIC)},
    )
    await db_session.execute(
        text(
            "INSERT INTO mastery (student_id, topic_id, level, attempts_count) "
            "VALUES (CAST(:s AS uuid), CAST(:t AS uuid), 0.31, 4) "
            "ON CONFLICT (student_id, topic_id) DO NOTHING"
        ),
        {"s": str(STUDENT), "t": str(TOPIC)},
    )
    session_id = uuid4()
    await db_session.execute(
        text(
            "INSERT INTO sessions (id, student_id, course_id) "
            "VALUES (CAST(:id AS uuid), CAST(:s AS uuid), CAST(:c AS uuid))"
        ),
        {"id": str(session_id), "s": str(STUDENT), "c": str(COURSE)},
    )
    for idx, score in enumerate((4.0, 5.0, 8.0)):
        await db_session.execute(
            text(
                "INSERT INTO attempts (id, student_id, topic_id, question_id, session_id, "
                "answer, score, rubric_result, error_type, created_at) VALUES "
                "(CAST(:id AS uuid), CAST(:s AS uuid), CAST(:t AS uuid), "
                "CAST(:q AS uuid), CAST(:ses AS uuid), 'resp', :score, '[]'::jsonb, "
                ":err, now() - CAST(:d AS int) * interval '1 day')"
            ),
            {
                "id": str(uuid4()),
                "s": str(STUDENT),
                "t": str(TOPIC),
                "q": str(QUESTION),
                "ses": str(session_id),
                "score": score,
                "err": "join_sin_condicion" if idx < 2 else None,
                "d": idx,
            },
        )
    await db_session.commit()

    service = ProgressService(ProgressRepository(db_session))
    principal = Principal(institution_id=INST, student_id=STUDENT, api_key_id=uuid4())

    start = time.perf_counter()
    report = await service.progress(principal, STUDENT)
    elapsed = time.perf_counter() - start

    assert elapsed < 0.5
    assert len(report.topics) == 3
    assert report.weakest_topics[0].title == "JOINs"
    assert len(report.recent_attempts) == 3
    assert len(report.weekly) >= 1
    steps = await service.next_step(principal, STUDENT)
    assert steps[0].title == "JOINs"
    assert "join_sin_condicion" in steps[0].reason

    with pytest.raises(ForbiddenError):
        await service.progress(principal, OTHER)


def test_openapi_exposes_progress_routes() -> None:
    app = create_app(
        Settings(
            _env_file=None, database_url="postgresql+asyncpg://test:test@localhost/test"
        )
    )
    paths = app.openapi()["paths"]
    assert "/students/{student_id}/next-step" in paths
    assert "/students/{student_id}/progress" in paths
