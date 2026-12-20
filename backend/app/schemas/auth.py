from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ApiKeyRecord:
    """Proyección de una clave, sin el token en claro."""

    id: UUID
    institution_id: UUID
    key_hash: str
    active: bool = True


@dataclass(frozen=True)
class ApiKeyPrincipal:
    """Identidad de una petición de administración: solo institución."""

    id: UUID
    institution_id: UUID


@dataclass(frozen=True)
class IssuedApiKey:
    """Token nuevo (una sola vez) junto al id de la clave persistida."""

    id: UUID
    token: str


@dataclass(frozen=True)
class Principal:
    """Identidad resuelta de una petición: institución + estudiante."""

    institution_id: UUID
    student_id: UUID
    api_key_id: UUID
