from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass

API_KEY_PREFIX = "alm_"
_PREFIX_CHARS = 8
_TOKEN_BYTES = 32


@dataclass(frozen=True)
class GeneratedApiKey:
    """Valor devuelto una sola vez al crear o rotar una clave."""

    token: str
    key_prefix: str
    key_hash: str


def extract_prefix(token: str) -> str:
    """Parte pública de la clave: permite buscar sin revelar el secreto."""
    return token[: len(API_KEY_PREFIX) + _PREFIX_CHARS]


def extract_bearer_token(authorization: str | None) -> str | None:
    """Extrae el token de `Authorization: Bearer <token>`; None si está mal."""
    if not authorization:
        return None
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer":
        return None
    return token.strip() or None


def hash_api_key(token: str) -> str:
    """SHA-256 de una clave de alta entropía. El token en claro nunca se guarda."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_api_key(token: str, key_hash: str) -> bool:
    """Comparación en tiempo constante para evitar timing attacks."""
    return hmac.compare_digest(hash_api_key(token), key_hash)


def generate_api_key() -> GeneratedApiKey:
    token = API_KEY_PREFIX + secrets.token_urlsafe(_TOKEN_BYTES)
    return GeneratedApiKey(
        token=token,
        key_prefix=extract_prefix(token),
        key_hash=hash_api_key(token),
    )
