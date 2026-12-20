from __future__ import annotations

from typing import Protocol, runtime_checkable
from uuid import UUID

from app.core.errors import (
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    UnauthorizedError,
)
from app.core.rate_limit import RateLimitResult
from app.core.security import (
    extract_prefix,
    generate_api_key,
    verify_api_key,
)
from app.schemas.auth import ApiKeyPrincipal, ApiKeyRecord, IssuedApiKey, Principal

STUDENT_HEADER = "X-Student-Id"


def parse_uuid(value: str | None, label: str) -> UUID:
    if not value:
        raise UnauthorizedError(f"Falta la cabecera {label}.")
    try:
        return UUID(value)
    except (ValueError, AttributeError, TypeError) as exc:
        raise UnauthorizedError(f"{label} no es un UUID válido.") from exc


@runtime_checkable
class ApiKeyStore(Protocol):
    async def find_active_by_prefix(self, prefix: str) -> ApiKeyRecord | None: ...

    async def find_active_by_id_for_institution(
        self, key_id: UUID, institution_id: UUID
    ) -> ApiKeyRecord | None: ...

    async def create(
        self, institution_id: UUID, key_prefix: str, key_hash: str
    ) -> ApiKeyRecord: ...

    async def rotate(self, key_id: UUID, new_prefix: str, new_hash: str) -> bool: ...

    async def revoke(self, key_id: UUID) -> bool: ...

    async def commit(self) -> None: ...


@runtime_checkable
class StudentStore(Protocol):
    async def belongs_to_institution(
        self, student_id: UUID, institution_id: UUID
    ) -> bool: ...


@runtime_checkable
class RateLimiter(Protocol):
    async def check_and_consume(self, key: str) -> RateLimitResult: ...


class AuthService:
    """Autenticación, autorización y gestión de claves. Sin FastAPI.

    La misma clase la usan la API REST y, más adelante, el servidor MCP.
    """

    def __init__(
        self, keys: ApiKeyStore, students: StudentStore, limiter: RateLimiter
    ) -> None:
        self._keys = keys
        self._students = students
        self._limiter = limiter

    async def _resolve_key(self, api_key: str | None) -> ApiKeyRecord:
        if not api_key:
            raise UnauthorizedError("Falta la clave de API.")
        record = await self._keys.find_active_by_prefix(extract_prefix(api_key))
        if (
            record is None
            or not record.active
            or not verify_api_key(api_key, record.key_hash)
        ):
            raise UnauthorizedError("Clave de API no válida.")
        allowed = await self._limiter.check_and_consume(str(record.id))
        if not allowed.allowed:
            raise RateLimitError(
                "Demasiadas peticiones con esta clave.",
                retry_after_seconds=allowed.retry_after_seconds,
            )
        return record

    async def authenticate(
        self, api_key: str | None, student_id: str | None
    ) -> Principal:
        record = await self._resolve_key(api_key)
        parsed_student = parse_uuid(student_id, STUDENT_HEADER)
        if not await self._students.belongs_to_institution(
            parsed_student, record.institution_id
        ):
            raise ForbiddenError(
                "El estudiante no pertenece a la institución de la clave."
            )
        return Principal(
            institution_id=record.institution_id,
            student_id=parsed_student,
            api_key_id=record.id,
        )

    async def authenticate_institution(self, api_key: str | None) -> ApiKeyPrincipal:
        record = await self._resolve_key(api_key)
        return ApiKeyPrincipal(id=record.id, institution_id=record.institution_id)

    async def create_key(self, institution_id: UUID) -> IssuedApiKey:
        generated = generate_api_key()
        created = await self._keys.create(
            institution_id, generated.key_prefix, generated.key_hash
        )
        await self._keys.commit()
        return IssuedApiKey(id=created.id, token=generated.token)

    async def rotate_key(self, key_id: UUID, institution_id: UUID) -> IssuedApiKey:
        owned = await self._keys.find_active_by_id_for_institution(
            key_id, institution_id
        )
        if owned is None:
            raise NotFoundError(
                "No hay una clave activa de esta institución con ese id."
            )
        generated = generate_api_key()
        if not await self._keys.rotate(
            key_id, generated.key_prefix, generated.key_hash
        ):
            raise NotFoundError(
                "No hay una clave activa de esta institución con ese id."
            )
        await self._keys.commit()
        return IssuedApiKey(id=key_id, token=generated.token)

    async def revoke_key(self, key_id: UUID, institution_id: UUID) -> None:
        owned = await self._keys.find_active_by_id_for_institution(
            key_id, institution_id
        )
        if owned is None:
            raise NotFoundError(
                "No hay una clave activa de esta institución con ese id."
            )
        await self._keys.revoke(key_id)
        await self._keys.commit()
