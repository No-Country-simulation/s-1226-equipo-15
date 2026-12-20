from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class CreatedApiKeyResponse(BaseModel):
    token: str
    key_id: UUID
