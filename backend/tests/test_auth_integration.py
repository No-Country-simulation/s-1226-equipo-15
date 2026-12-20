from __future__ import annotations

import os
from pathlib import Path
from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.config import Settings
from app.core.errors import (
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    UnauthorizedError,
)
from app.core.rate_limit import RedisRateLimiter
from app.core.security import GeneratedApiKey, generate_api_key
from app.db.session import create_engine, create_session_factory
from app.repositories.auth import ApiKeyRepository, StudentRepository
from app.services.auth import AuthService

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"
INST_A = UUID("a0000000-0000-0000-0000-000000000001")
INST_B = UUID("b0000000-0000-0000-0000-000000000002")
STUD_A = UUID("a0000000-0000-0000-0000-000000000011")
STUD_B = UUID("b0000000-0000-0000-0000-000000000012")


def _statements(sql: str) -> list[str]:
    without_comments = "\n".join(
        line for line in sql.splitlines() if not line.strip().startswith("--")
    )
    return [part.strip() for part in without_comments.split(";") if part.strip()]


async def _seed_student(
    session: AsyncSession, institution_id: UUID, student_id: UUID, email: str
) -> None:
    await session.execute(
        text("INSERT INTO institutions (id, name) VALUES (CAST(:id AS uuid), :name)"),
        {"id": str(institution_id), "name": "Institución sintética de integración"},
    )
    await session.execute(
        text(
            "INSERT INTO students "
            "(id, institution_id, student_code, name, email) "
            "VALUES (CAST(:id AS uuid), CAST(:inst AS uuid), :code, :name, :email)"
        ),
        {
            "id": str(student_id),
            "inst": str(institution_id),
            "code": f"IT-{student_id.hex[:6]}",
            "name": "Estudiante sintético",
            "email": email,
        },
    )
    await session.commit()


async def _issue_key(
    session: AsyncSession, institution_id: UUID, repo: ApiKeyRepository
) -> GeneratedApiKey:
    generated = generate_api_key()
    await repo.create(institution_id, generated.key_prefix, generated.key_hash)
    await session.commit()
    return generated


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
    for statement in _statements(
        (MIGRATIONS / "0001_auth_up.sql").read_text(encoding="utf-8")
    ):
        async with engine.begin() as conn:
            await conn.execute(text(statement))
    yield engine
    for statement in _statements(
        (MIGRATIONS / "0001_auth_down.sql").read_text(encoding="utf-8")
    ):
        async with engine.begin() as conn:
            await conn.execute(text(statement))
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(db_engine: AsyncEngine) -> AsyncSession:
    async with create_session_factory(db_engine)() as session:
        await session.execute(
            text("TRUNCATE TABLE institution_api_keys, students, institutions CASCADE")
        )
        await session.commit()
        yield session


@pytest_asyncio.fixture
async def redis_client():
    client = Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))
    try:
        await client.ping()
    except RedisError:
        await client.aclose()
        pytest.skip("Redis no disponible: se omiten tests de integración")
    prefix = f"cat39:{uuid4().hex}:"
    yield client, prefix
    keys = [key async for key in client.scan_iter(match=f"{prefix}*")]
    if keys:
        await client.delete(*keys)
    await client.aclose()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_tenant_isolation_with_real_rows(db_session, redis_client) -> None:
    await _seed_student(db_session, INST_A, STUD_A, "a@sintetico.edu")
    await _seed_student(db_session, INST_B, STUD_B, "b@sintetico.edu")
    repo = ApiKeyRepository(db_session)
    key_a = await _issue_key(db_session, INST_A, repo)
    key_b = await _issue_key(db_session, INST_B, repo)
    client, prefix = redis_client
    service = AuthService(
        repo,
        StudentRepository(db_session),
        RedisRateLimiter(client, 100, 60, prefix),
    )

    principal = await service.authenticate(key_a.token, str(STUD_A))
    assert principal.institution_id == INST_A
    assert principal.student_id == STUD_A

    with pytest.raises(ForbiddenError):
        await service.authenticate(key_a.token, str(STUD_B))
    with pytest.raises(ForbiddenError):
        await service.authenticate(key_b.token, str(STUD_A))
    with pytest.raises(UnauthorizedError):
        await service.authenticate("alm_no_existe", str(STUD_A))


@pytest.mark.integration
@pytest.mark.asyncio
async def test_revoked_key_is_rejected_immediately(db_session, redis_client) -> None:
    await _seed_student(db_session, INST_A, STUD_A, "a@sintetico.edu")
    repo = ApiKeyRepository(db_session)
    generated = await _issue_key(db_session, INST_A, repo)
    client, prefix = redis_client
    service = AuthService(
        repo,
        StudentRepository(db_session),
        RedisRateLimiter(client, 100, 60, prefix),
    )

    assert (
        await service.authenticate(generated.token, str(STUD_A))
    ).student_id == STUD_A
    await service.revoke_key(
        (await repo.find_active_by_prefix(generated.key_prefix)).id, INST_A
    )

    with pytest.raises(UnauthorizedError):
        await service.authenticate(generated.token, str(STUD_A))


@pytest.mark.integration
@pytest.mark.asyncio
async def test_rotation_invalidates_old_key(db_session, redis_client) -> None:
    await _seed_student(db_session, INST_A, STUD_A, "a@sintetico.edu")
    repo = ApiKeyRepository(db_session)
    old = await _issue_key(db_session, INST_A, repo)
    client, prefix = redis_client
    service = AuthService(
        repo,
        StudentRepository(db_session),
        RedisRateLimiter(client, 100, 60, prefix),
    )
    record = await repo.find_active_by_prefix(old.key_prefix)

    new = await service.rotate_key(record.id, INST_A)
    assert new.id == record.id

    with pytest.raises(UnauthorizedError):
        await service.authenticate(old.token, str(STUD_A))
    assert (await service.authenticate(new.token, str(STUD_A))).student_id == STUD_A


@pytest.mark.integration
@pytest.mark.asyncio
async def test_rate_limit_with_real_redis(db_session, redis_client) -> None:
    await _seed_student(db_session, INST_A, STUD_A, "a@sintetico.edu")
    repo = ApiKeyRepository(db_session)
    generated = await _issue_key(db_session, INST_A, repo)
    client, prefix = redis_client
    service = AuthService(
        repo,
        StudentRepository(db_session),
        RedisRateLimiter(client, 2, 60, prefix),
    )

    assert await service.authenticate(generated.token, str(STUD_A))
    assert await service.authenticate(generated.token, str(STUD_A))
    with pytest.raises(RateLimitError) as exc_info:
        await service.authenticate(generated.token, str(STUD_A))
    assert exc_info.value.headers["Retry-After"].isdigit()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_admin_cannot_touch_other_institution(db_session, redis_client) -> None:
    await _seed_student(db_session, INST_A, STUD_A, "a@sintetico.edu")
    await _seed_student(db_session, INST_B, STUD_B, "b@sintetico.edu")
    repo = ApiKeyRepository(db_session)
    await _issue_key(db_session, INST_A, repo)
    key_b = await _issue_key(db_session, INST_B, repo)
    record_b = await repo.find_active_by_prefix(key_b.key_prefix)
    client, prefix = redis_client
    service = AuthService(
        repo,
        StudentRepository(db_session),
        RedisRateLimiter(client, 100, 60, prefix),
    )

    with pytest.raises(NotFoundError):
        await service.rotate_key(record_b.id, INST_A)
    with pytest.raises(NotFoundError):
        await service.revoke_key(record_b.id, INST_A)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_migration_up_and_down_is_reversible(db_engine: AsyncEngine) -> None:
    schema = "cat39_" + uuid4().hex[:8]
    up = _statements((MIGRATIONS / "0001_auth_up.sql").read_text(encoding="utf-8"))
    down = _statements((MIGRATIONS / "0001_auth_down.sql").read_text(encoding="utf-8"))

    async with db_engine.begin() as conn:
        await conn.execute(text(f"CREATE SCHEMA {schema}"))
        await conn.execute(text(f"SET search_path TO {schema}"))
        for statement in up:
            await conn.execute(text(statement))
        present = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'institution_api_keys'"
            ),
            {"schema": schema},
        )
        assert present.scalar_one() == "institution_api_keys"

        for statement in down:
            await conn.execute(text(statement))
        gone = await conn.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = :schema AND table_name = 'institution_api_keys'"
            ),
            {"schema": schema},
        )
        assert gone.scalar_one_or_none() is None
        await conn.execute(text("SET search_path TO public"))
        await conn.execute(text(f"DROP SCHEMA {schema}"))
