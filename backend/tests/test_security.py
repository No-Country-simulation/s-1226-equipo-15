from __future__ import annotations

from app.core.security import (
    API_KEY_PREFIX,
    extract_bearer_token,
    extract_prefix,
    generate_api_key,
    hash_api_key,
    verify_api_key,
)


def test_generate_api_key_is_hashable_and_verifiable() -> None:
    generated = generate_api_key()

    assert generated.token.startswith(API_KEY_PREFIX)
    assert generated.key_prefix == extract_prefix(generated.token)
    assert generated.key_hash == hash_api_key(generated.token)
    assert generated.token not in (generated.key_hash, generated.key_prefix)
    assert len(generated.key_hash) == 64
    assert verify_api_key(generated.token, generated.key_hash) is True


def test_verify_rejects_wrong_token() -> None:
    generated = generate_api_key()
    assert verify_api_key(generated.token + "x", generated.key_hash) is False
    assert verify_api_key("alm_otra_clave", generated.key_hash) is False


def test_extract_bearer_token() -> None:
    assert extract_bearer_token("Bearer alm_abc") == "alm_abc"
    assert extract_bearer_token("bearer alm_abc") == "alm_abc"
    assert extract_bearer_token("Basic alm_abc") is None
    assert extract_bearer_token("Bearer") is None
    assert extract_bearer_token(None) is None
