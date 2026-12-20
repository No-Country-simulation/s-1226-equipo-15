from __future__ import annotations

from uuid import UUID

from app.schemas.api_keys import CreatedApiKeyResponse
from app.services.auth import AuthService


class ApiKeyController:
    """Traduce la gestión de claves a respuestas HTTP. Sin lógica de dominio."""

    def __init__(self, service: AuthService) -> None:
        self._service = service

    async def create(self, institution_id: UUID) -> CreatedApiKeyResponse:
        issued = await self._service.create_key(institution_id)
        return CreatedApiKeyResponse(token=issued.token, key_id=issued.id)

    async def rotate(self, key_id: UUID, institution_id: UUID) -> CreatedApiKeyResponse:
        issued = await self._service.rotate_key(key_id, institution_id)
        return CreatedApiKeyResponse(token=issued.token, key_id=issued.id)

    async def revoke(self, key_id: UUID, institution_id: UUID) -> None:
        await self._service.revoke_key(key_id, institution_id)
