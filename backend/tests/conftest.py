from __future__ import annotations

from collections.abc import Iterator
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_auth_service
from app.core.config import Settings
from app.core.rate_limit import RateLimitResult
from app.core.security import generate_api_key
from app.main import create_app
from app.schemas.auth import ApiKeyRecord
from app.services.auth import AuthService

INSTITUTION_ID = UUID("11111111-1111-1111-1111-111111111111")
OTHER_INSTITUTION_ID = UUID("22222222-2222-2222-2222-222222222222")
STUDENT_ID = UUID("33333333-3333-3333-3333-333333333333")
OTHER_STUDENT_ID = UUID("44444444-4444-4444-4444-444444444444")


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
