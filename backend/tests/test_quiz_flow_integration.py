from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from conftest import MIGRATIONS, sql_statements
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.config import Settings
from app.core.embeddings import FakeEmbedder
from app.core.errors import ForbiddenError
from app.main import create_app
from app.schemas.auth import Principal
from app.services.quiz_flow import QuizFlowService

SEEDS = Path(__file__).resolve().parents[1] / "seeds"
STUDENT = UUID("33333333-3333-3333-3333-333333333331")
OTHER = UUID("33333333-3333-3333-3333-333333333332")
INSTITUTION = UUID("11111111-1111-1111-1111-111111111111")
TOPIC = UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1")


class StubGenerator:
    def __init__(self, responses: list[str]) -> None:
        self.responses = list(responses)

    async def generate(
        self, messages: object, *, response_format: object = None
    ) -> str:
        return self.responses.pop(0)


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
        {
            "id": str(session_id),
            "s": str(STUDENT),
            "c": str(UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")),
        },
    )
    vec = "[" + ",".join(str(v) for v in await FakeEmbedder().embed("SELECT")) + "]"
    await db_session.execute(
        text(
            "INSERT INTO content_chunks (id, topic_id, text, embedding, source_ref) "
            "VALUES (CAST(:id AS uuid), CAST(:t AS uuid), :body, CAST(:vec AS vector), :src)"
        ),
        {
            "id": str(uuid4()),
            "t": str(TOPIC),
            "body": "SELECT proyecta columnas; DISTINCT elimina duplicados.",
            "vec": vec,
            "src": "sql-basico/select.md",
        },
    )
    await db_session.commit()
    return session_id


def _quiz_json() -> str:
    return json.dumps(
        {
            "questions": [
                {
                    "type": "multiple_choice",
                    "prompt": "¿Qué elimina DISTINCT?",
                    "options": [{"texto": "Duplicados"}, {"texto": "Columnas"}],
                    "difficulty": "media",
                    "rubric": [
                        {"nombre": "exactitud", "peso": 0.7, "descripcion": "Concepto"},
                        {"nombre": "claridad", "peso": 0.3, "descripcion": "Claro"},
                    ],
                    "source_ref": "sql-basico/select.md",
                }
            ]
        },
        ensure_ascii=False,
    )


def _eval_json() -> str:
    return json.dumps(
        {
            "score": 0.8,
            "feedback": "Revisa la diferencia entre columnas y filas.",
            "justificacion": [
                {"nombre": "exactitud", "puntaje": 0.8, "comentario": "Correcto"},
                {"nombre": "claridad", "puntaje": 0.8, "comentario": "Claro"},
            ],
            "error_type": None,
        },
        ensure_ascii=False,
    )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_quiz_and_attempt_full_flow_with_idempotency(
    db_session: AsyncSession,
) -> None:
    session_id = await _seed(db_session)
    # The demo seed creates this student's mastery with eight attempts.
    # Remove that row so this test measures a first attempt and its replay.
    await db_session.execute(
        text(
            "DELETE FROM mastery WHERE student_id = CAST(:student AS uuid) "
            "AND topic_id = CAST(:topic AS uuid)"
        ),
        {"student": str(STUDENT), "topic": str(TOPIC)},
    )
    await db_session.commit()
    service = QuizFlowService(
        db_session, generator=StubGenerator([_quiz_json(), _eval_json()])
    )
    principal = Principal(
        institution_id=INSTITUTION, student_id=STUDENT, api_key_id=uuid4()
    )

    quiz = await service.create_quiz(principal, topic_id=TOPIC, count=1)
    assert len(quiz) == 1
    question_id = quiz[0].id

    first = await service.submit_attempt(
        principal,
        question_id=question_id,
        session_id=session_id,
        answer="Duplicados",
        idempotency_key="clave-idempotente-123",
    )
    assert first.score == pytest.approx(8.0)
    assert first.attempts_count == 1
    assert 0 < first.level <= 1

    second = await service.submit_attempt(
        principal,
        question_id=question_id,
        session_id=session_id,
        answer="Duplicados",
        idempotency_key="clave-idempotente-123",
    )
    assert second.attempt_id == first.attempt_id
    assert second.attempts_count == 1


@pytest.mark.integration
@pytest.mark.asyncio
async def test_isolation_from_other_student(db_session: AsyncSession) -> None:
    session_id = await _seed(db_session)
    service = QuizFlowService(
        db_session, generator=StubGenerator([_quiz_json(), _eval_json()])
    )
    owner = Principal(
        institution_id=INSTITUTION, student_id=STUDENT, api_key_id=uuid4()
    )
    other = Principal(institution_id=INSTITUTION, student_id=OTHER, api_key_id=uuid4())

    quiz = await service.create_quiz(owner, topic_id=TOPIC, count=1)
    with pytest.raises(ForbiddenError):
        await service.submit_attempt(
            other,
            question_id=quiz[0].id,
            session_id=session_id,
            answer="x",
        )


def test_openapi_exposes_quiz_routes() -> None:
    app = create_app(
        Settings(
            _env_file=None, database_url="postgresql+asyncpg://test:test@localhost/test"
        )
    )
    paths = app.openapi()["paths"]
    assert "/quizzes" in paths
    assert "/attempts" in paths


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_0005_is_reversible(db_engine: AsyncEngine) -> None:
    schema = "cat33_" + uuid4().hex[:8]
    up = [
        statement
        for name in (
            "0001_auth_up.sql",
            "0002_rag_up.sql",
            "0003_mastery_up.sql",
            "0004_evaluation_up.sql",
            "0005_attempt_idempotency_up.sql",
        )
        for statement in sql_statements((MIGRATIONS / name).read_text(encoding="utf-8"))
    ]
    down = sql_statements(
        (MIGRATIONS / "0005_attempt_idempotency_down.sql").read_text(encoding="utf-8")
    )
    async with db_engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA {schema}"))
        await conn.execute(text(f"SET search_path TO {schema}, public"))
        for statement in up:
            await conn.execute(text(statement))
        cols = await conn.execute(
            text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = :schema AND table_name = 'attempts' "
                "AND column_name = 'idempotency_key'"
            ),
            {"schema": schema},
        )
        assert cols.scalar_one() == "idempotency_key"
        for statement in down:
            await conn.execute(text(statement))
        gone = await conn.execute(
            text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = :schema AND table_name = 'attempts' "
                "AND column_name = 'idempotency_key'"
            ),
            {"schema": schema},
        )
        assert gone.scalar_one_or_none() is None
        await conn.execute(text("SET search_path TO public"))
        await conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
