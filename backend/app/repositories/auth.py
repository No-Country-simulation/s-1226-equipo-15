from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.institution_api_key import InstitutionApiKey
from app.db.models.student import Student
from app.schemas.auth import ApiKeyRecord


class ApiKeyRepository:
    """Acceso a `institution_api_keys`. No decide autenticación."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_active_by_prefix(self, prefix: str) -> ApiKeyRecord | None:
        result = await self._session.execute(
            select(InstitutionApiKey).where(
                InstitutionApiKey.key_prefix == prefix,
                InstitutionApiKey.active.is_(True),
            )
        )
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return ApiKeyRecord(
            id=row.id,
            institution_id=row.institution_id,
            key_hash=row.key_hash,
            active=row.active,
        )

    async def find_active_by_id_for_institution(
        self, key_id: UUID, institution_id: UUID
    ) -> ApiKeyRecord | None:
        result = await self._session.execute(
            select(InstitutionApiKey).where(
                InstitutionApiKey.id == key_id,
                InstitutionApiKey.institution_id == institution_id,
                InstitutionApiKey.active.is_(True),
            )
        )
        row = result.scalar_one_or_none()
        if row is None:
            return None
        return ApiKeyRecord(
            id=row.id,
            institution_id=row.institution_id,
            key_hash=row.key_hash,
            active=row.active,
        )

    async def commit(self) -> None:
        await self._session.commit()

    async def create(
        self, institution_id: UUID, key_prefix: str, key_hash: str
    ) -> ApiKeyRecord:
        key = InstitutionApiKey(
            institution_id=institution_id,
            key_prefix=key_prefix,
            key_hash=key_hash,
        )
        self._session.add(key)
        await self._session.flush()
        return ApiKeyRecord(
            id=key.id,
            institution_id=key.institution_id,
            key_hash=key.key_hash,
            active=key.active,
        )

    async def revoke(self, key_id: UUID) -> bool:
        key = await self._session.get(InstitutionApiKey, key_id)
        if key is None or not key.active:
            return False
        key.active = False
        await self._session.flush()
        return True

    async def rotate(self, key_id: UUID, new_prefix: str, new_hash: str) -> bool:
        key = await self._session.get(InstitutionApiKey, key_id)
        if key is None or not key.active:
            return False
        key.key_prefix = new_prefix
        key.key_hash = new_hash
        await self._session.flush()
        return True


class StudentRepository:
    """Resuelve pertenencia de un estudiante a una institución."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def belongs_to_institution(
        self, student_id: UUID, institution_id: UUID
    ) -> bool:
        result = await self._session.execute(
            select(Student.id).where(
                Student.id == student_id,
                Student.institution_id == institution_id,
            )
        )
        return result.scalar_one_or_none() is not None
