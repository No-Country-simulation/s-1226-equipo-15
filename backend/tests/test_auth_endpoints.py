from __future__ import annotations

from uuid import uuid4

from conftest import (
    INSTITUTION_ID,
    OTHER_STUDENT_ID,
    STUDENT_ID,
    StubLimiter,
    StubStudents,
)
from fastapi.testclient import TestClient

from app.api.deps import get_auth_service
from app.core.config import Settings
from app.core.rate_limit import RateLimitResult
from app.main import create_app
from app.services.auth import AuthService


def auth_headers(api_key, student_id=STUDENT_ID) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key.token}",
        "X-Student-Id": str(student_id),
    }


def test_auth_me_returns_resolved_identity(client, api_key) -> None:
    response = client.get("/auth/me", headers=auth_headers(api_key))

    assert response.status_code == 200
    body = response.json()
    assert body["student_id"] == str(STUDENT_ID)
    assert body["institution_id"] == str(INSTITUTION_ID)
    assert response.headers["X-Request-ID"]


def test_auth_me_without_key_returns_standard_error(client) -> None:
    response = client.get("/auth/me", headers={"X-Student-Id": str(STUDENT_ID)})
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"


def test_auth_me_with_basic_scheme_is_unauthorized(client, api_key) -> None:
    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Basic {api_key.token}",
            "X-Student-Id": str(STUDENT_ID),
        },
    )
    assert response.status_code == 401


def test_auth_me_rejects_student_from_another_institution(client, api_key) -> None:
    response = client.get("/auth/me", headers=auth_headers(api_key, OTHER_STUDENT_ID))
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_rate_limited_response_includes_retry_after(api_key, keys) -> None:
    settings = Settings(database_url="postgresql+asyncpg://test:test@localhost/test")
    app = create_app(settings)
    denied = RateLimitResult(allowed=False, retry_after_seconds=7)
    app.dependency_overrides[get_auth_service] = lambda: AuthService(
        keys, StubStudents(), StubLimiter(denied)
    )
    with TestClient(app) as test_client:
        response = test_client.get("/auth/me", headers=auth_headers(api_key))

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "7"
    assert response.json()["error"]["code"] == "rate_limited"


def test_admin_create_rotate_and_revoke(client, api_key, keys) -> None:
    headers = {"Authorization": f"Bearer {api_key.token}"}

    created = client.post("/admin/api-keys", headers=headers)
    assert created.status_code == 201
    assert created.json()["token"].startswith("alm_")

    rotated = client.post(f"/admin/api-keys/{keys.record.id}/rotate", headers=headers)
    assert rotated.status_code == 200
    assert rotated.json()["key_id"] == str(keys.record.id)

    revoked = client.post(f"/admin/api-keys/{keys.record.id}/revoke", headers=headers)
    assert revoked.status_code == 204


def test_admin_cannot_rotate_key_of_another_institution(client, api_key) -> None:
    response = client.post(
        f"/admin/api-keys/{uuid4()}/rotate",
        headers={"Authorization": f"Bearer {api_key.token}"},
    )
    assert response.status_code == 404


def test_health_keeps_working_without_auth(client) -> None:
    assert client.get("/health").status_code in (200, 503)
