from __future__ import annotations

from uuid import UUID, uuid4

import pytest
from conftest import MIGRATIONS, sql_statements
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.embeddings import EMBEDDING_DIM
from app.repositories.content import ContentChunkRepository

TOPIC_A = UUID("11111111-2222-3333-4444-555555555555")
TOPIC_B = UUID("99999999-2222-3333-4444-555555555555")
COURSE = UUID("cccccccc-cccc-cccc-cccc-cccccccccccc")
INSTITUTION = UUID("dddddddd-dddd-dddd-dddd-dddddddddddd")


def _vector(first: float) -> list[float]:
    values = [0.0] * EMBEDDING_DIM
    values[0] = first
    return values


async def _seed(session: AsyncSession) -> None:
    await session.execute(
        text("INSERT INTO institutions (id, name) VALUES (CAST(:id AS uuid), 'demo')"),
        {"id": str(INSTITUTION)},
    )
    await session.execute(
        text(
            "INSERT INTO courses (id, institution_id, title, description) "
            "VALUES (CAST(:id AS uuid), CAST(:inst AS uuid), 'SQL básico', 'Curso demo')"
        ),
        {"id": str(COURSE), "inst": str(INSTITUTION)},
    )
    for topic in (TOPIC_A, TOPIC_B):
        await session.execute(
            text(
                "INSERT INTO topics (id, course_id, title, position) "
                "VALUES (CAST(:id AS uuid), CAST(:course AS uuid), 'Tema', 1)"
            ),
            {"id": str(topic), "course": str(COURSE)},
        )
    for chunk_id, topic, first, body in (
        (uuid4(), TOPIC_A, 1.0, "coincide con la consulta"),
        (uuid4(), TOPIC_A, 0.0, "ortogonal"),
        (uuid4(), TOPIC_B, 1.0, "otro tema"),
    ):
        await session.execute(
            text(
                "INSERT INTO content_chunks (id, topic_id, text, embedding, source_ref) "
                "VALUES (CAST(:id AS uuid), CAST(:topic AS uuid), :body, "
                "CAST(:vec AS vector), :source)"
            ),
            {
                "id": str(chunk_id),
                "topic": str(topic),
                "body": body,
                "vec": "[" + ",".join(str(v) for v in _vector(first)) + "]",
                "source": "material-demo.md",
            },
        )
    await session.commit()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_global_and_topic_filtered_top_k(db_session: AsyncSession) -> None:
    await _seed(db_session)
    repo = ContentChunkRepository(db_session)

    global_hits = await repo.search(_vector(1.0), k=2)
    assert len(global_hits) == 2
    assert global_hits[0].distance == pytest.approx(0.0)
    assert global_hits[0].source_ref == "material-demo.md"

    scoped = await repo.search(_vector(1.0), topic_id=TOPIC_B, k=5)
    assert len(scoped) == 1
    assert scoped[0].topic_id == TOPIC_B
    assert "otro tema" in scoped[0].text


@pytest.mark.integration
@pytest.mark.asyncio
async def test_vector_index_is_usable(db_session: AsyncSession) -> None:
    await _seed(db_session)
    vector_literal = "[" + ",".join(str(v) for v in _vector(1.0)) + "]"
    await db_session.execute(text("SET enable_seqscan = off"))
    plan = await db_session.execute(
        text(
            "EXPLAIN SELECT id FROM content_chunks "
            "ORDER BY embedding <=> CAST(:vec AS vector) LIMIT 5"
        ),
        {"vec": vector_literal},
    )
    description = "\n".join(row[0] for row in plan.all())
    assert "hnsw" in description.lower()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_0002_is_reversible(db_engine: AsyncEngine) -> None:
    schema = "cat20_" + uuid4().hex[:8]
    up_auth = sql_statements(
        (MIGRATIONS / "0001_auth_up.sql").read_text(encoding="utf-8")
    )
    up = sql_statements((MIGRATIONS / "0002_rag_up.sql").read_text(encoding="utf-8"))
    down = sql_statements(
        (MIGRATIONS / "0002_rag_down.sql").read_text(encoding="utf-8")
    )

    async with db_engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA {schema}"))
        await conn.execute(text(f"SET search_path TO {schema}, public"))
        for statement in [*up_auth, *up]:
            await conn.execute(text(statement))
        present = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'content_chunks'"
            ),
            {"schema": schema},
        )
        assert present.scalar_one() == "content_chunks"
        resources = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'resources'"
            ),
            {"schema": schema},
        )
        assert resources.scalar_one() == "resources"

        for statement in down:
            await conn.execute(text(statement))
        gone = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'content_chunks'"
            ),
            {"schema": schema},
        )
        assert gone.scalar_one_or_none() is None
        await conn.execute(text("SET search_path TO public"))
        await conn.execute(text(f"DROP SCHEMA {schema} CASCADE"))
