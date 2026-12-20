from __future__ import annotations

from uuid import uuid4

import pytest
from conftest import INSTITUTION_ID, OTHER_STUDENT_ID, STUDENT_ID, StubStudents

from app.core.errors import (
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    UnauthorizedError,
)
from app.core.rate_limit import RateLimitResult
from app.services.auth import AuthService


@pytest.mark.asyncio
async def test_authenticate_resolves_institution_and_student(api_key, service) -> None:
    principal = await service.authenticate(api_key.token, str(STUDENT_ID))

    assert principal.institution_id == INSTITUTION_ID
    assert principal.student_id == STUDENT_ID
    assert principal.api_key_id is not None


@pytest.mark.asyncio
async def test_authenticate_institution_for_admin(api_key, service) -> None:
    principal = await service.authenticate_institution(api_key.token)
    assert principal.institution_id == INSTITUTION_ID


@pytest.mark.asyncio
async def test_missing_or_invalid_key_is_unauthorized(api_key, service) -> None:
    with pytest.raises(UnauthorizedError):
        await service.authenticate(None, str(STUDENT_ID))
    with pytest.raises(UnauthorizedError):
        await service.authenticate("alm_otra_clave_invalida", str(STUDENT_ID))
    with pytest.raises(UnauthorizedError):
        await service.authenticate(api_key.token, None)


@pytest.mark.asyncio
async def test_student_of_another_institution_is_forbidden(api_key, service) -> None:
    with pytest.raises(ForbiddenError):
        await service.authenticate(api_key.token, str(OTHER_STUDENT_ID))


@pytest.mark.asyncio
async def test_malformed_student_id_is_unauthorized(api_key, service) -> None:
    with pytest.raises(UnauthorizedError):
        await service.authenticate(api_key.token, "no-es-un-uuid")


@pytest.mark.asyncio
async def test_rate_limited_key_raises_429(api_key, limiter, keys) -> None:
    limiter.result = RateLimitResult(allowed=False, retry_after_seconds=7)
    service = AuthService(keys, StubStudents(), limiter)

    with pytest.raises(RateLimitError) as exc_info:
        await service.authenticate(api_key.token, str(STUDENT_ID))
    assert exc_info.value.status_code == 429
    assert exc_info.value.headers == {"Retry-After": "7"}


@pytest.mark.asyncio
async def test_admin_can_only_touch_own_institution(keys, limiter) -> None:
    service = AuthService(keys, StubStudents(), limiter)

    issued = await service.create_key(INSTITUTION_ID)
    assert issued.token.startswith("alm_")
    assert keys.commits == 1

    rotated = await service.rotate_key(keys.record.id, INSTITUTION_ID)
    assert rotated.id == keys.record.id

    with pytest.raises(NotFoundError):
        await service.rotate_key(uuid4(), INSTITUTION_ID)
    await service.revoke_key(keys.record.id, INSTITUTION_ID)
