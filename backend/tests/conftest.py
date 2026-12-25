from __future__ import annotations

import os
import re
from collections.abc import Iterator
from pathlib import Path
from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.api.deps import get_auth_service
from app.core.config import Settings
from app.core.rate_limit import RateLimitResult
from app.core.security import generate_api_key
from app.db.session import create_engine, create_session_factory
from app.main import create_app
from app.schemas.auth import ApiKeyRecord
from app.services.auth import AuthService

INSTITUTION_ID = UUID("11111111-1111-1111-1111-111111111111")
OTHER_INSTITUTION_ID = UUID("22222222-2222-2222-2222-222222222222")
STUDENT_ID = UUID("33333333-3333-3333-3333-333333333333")
OTHER_STUDENT_ID = UUID("44444444-4444-4444-4444-444444444444")
MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


def sql_statements(sql: str) -> list[str]:
    without_comments = "\n".join(
        line for line in sql.splitlines() if not line.strip().startswith("--")
    )
    statements = [part.strip() for part in without_comments.split(";") if part.strip()]
    # SQLAlchemy text() interpreta ":0.6" dentro de JSON como parámetro enlazado;
    # escapamos los dos puntos solo dentro de literales de cadena SQL.
    return [
        re.sub(r"'([^']*)'", lambda m: "'" + m.group(1).replace(":", r"\:") + "'", stmt)
        for stmt in statements
    ]


@pytest_asyncio.fixture
async def db_engine() -> AsyncEngine:
    settings = Settings(
        database_url=os.environ.get(
            "DATABASE_URL", "postgresql://test:test@localhost:5432/test"
        )
    )
    engine = create_engine(settings)
    try:
        async with engine.begin() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception:  # noqa: BLE001 - cualquier error de conexión => skip
        await engine.dispose()
        pytest.skip("Postgres no disponible: se omiten tests de integración")
    for name in (
        "0001_auth_up.sql",
        "0002_rag_up.sql",
        "0003_mastery_up.sql",
        "0004_evaluation_up.sql",
        "0005_attempt_idempotency_up.sql",
    ):
        for statement in sql_statements(
            (MIGRATIONS / name).read_text(encoding="utf-8")
        ):
            async with engine.begin() as conn:
                await conn.execute(text(statement))
    yield engine
    for name in (
        "0005_attempt_idempotency_down.sql",
        "0004_evaluation_down.sql",
        "0003_mastery_down.sql",
        "0002_rag_down.sql",
        "0001_auth_down.sql",
    ):
        for statement in sql_statements(
            (MIGRATIONS / name).read_text(encoding="utf-8")
        ):
            async with engine.begin() as conn:
                await conn.execute(text(statement))
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncSession:
    async with create_session_factory(db_engine)() as session:
        await session.execute(
            text(
                "TRUNCATE TABLE attempts, questions, rubrics, mastery, messages, sessions, "
                "content_chunks, resources, topics, courses, institution_api_keys, "
                "students, institutions CASCADE"
            )
        )
        await session.commit()
        yield session


class StubKeys:
    def __init__(self, prefix: str, record: ApiKeyRecord) -> None:
        self.prefix = prefix
        self.record = record
        self.commits = 0

    async def find_active_by_prefix(self, prefix: str) -> ApiKeyRecord | None:
        return self.record if prefix == self.prefix else None

    async def find_active_by_id_for_institution(
        self, key_id: UUID, institution_id: UUID
    ) -> ApiKeyRecord | None:
        if key_id == self.record.id and institution_id == self.record.institution_id:
            return self.record
        return None

    async def create(
        self, institution_id: UUID, key_prefix: str, key_hash: str
    ) -> ApiKeyRecord:
        return ApiKeyRecord(
            id=uuid4(), institution_id=institution_id, key_hash=key_hash
        )

    async def rotate(self, key_id: UUID, new_prefix: str, new_hash: str) -> bool:
        return key_id == self.record.id

    async def revoke(self, key_id: UUID) -> bool:
        return key_id == self.record.id

    async def commit(self) -> None:
        self.commits += 1


class StubStudents:
    async def belongs_to_institution(
        self, student_id: UUID, institution_id: UUID
    ) -> bool:
        return student_id == STUDENT_ID and institution_id == INSTITUTION_ID


class StubLimiter:
    def __init__(self, result: RateLimitResult | None = None) -> None:
        self.result = result or RateLimitResult(allowed=True)

    async def check_and_consume(self, key: str) -> RateLimitResult:
        return self.result


@pytest.fixture
def api_key():
    return generate_api_key()


@pytest.fixture
def keys(api_key) -> StubKeys:
    record = ApiKeyRecord(
        id=uuid4(),
        institution_id=INSTITUTION_ID,
        key_hash=api_key.key_hash,
    )
    return StubKeys(api_key.key_prefix, record)


@pytest.fixture
def limiter() -> StubLimiter:
    return StubLimiter()


@pytest.fixture
def service(keys, limiter) -> AuthService:
    return AuthService(keys, StubStudents(), limiter)


@pytest.fixture
def client(service) -> Iterator[TestClient]:
    settings = Settings(database_url="postgresql+asyncpg://test:test@localhost/test")
    app = create_app(settings)
    app.dependency_overrides[get_auth_service] = lambda: service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
