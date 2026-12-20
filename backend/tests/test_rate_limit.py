from __future__ import annotations

import pytest
from redis.exceptions import RedisError

from app.core import rate_limit
from app.core.errors import RateLimitBackendError
from app.core.rate_limit import FixedWindowRateLimiter, RedisRateLimiter


class FakeRedis:
    def __init__(self, *, fail: bool = False) -> None:
        self.data: dict[str, int] = {}
        self.fail = fail

    async def incr(self, key: str) -> int:
        if self.fail:
            raise RedisError("redis caído")
        self.data[key] = self.data.get(key, 0) + 1
        return self.data[key]

    async def ttl(self, key: str) -> int:
        return 60 if key in self.data else -2

    async def expire(self, key: str, seconds: int) -> bool:
        return key in self.data


@pytest.mark.asyncio
async def test_in_memory_limiter_allows_then_reports_retry(monkeypatch) -> None:
    clock = iter([0.0, 1.0, 2.0, 70.0])
    monkeypatch.setattr(rate_limit, "monotonic", lambda: next(clock))
    limiter = FixedWindowRateLimiter(limit=2, window_seconds=60)

    assert (await limiter.check_and_consume("key-1")).allowed is True
    assert (await limiter.check_and_consume("key-1")).allowed is True
    denied = await limiter.check_and_consume("key-1")
    assert denied.allowed is False
    assert denied.retry_after_seconds > 0
    assert (await limiter.check_and_consume("key-1")).allowed is True


@pytest.mark.asyncio
async def test_redis_limiter_counts_per_key() -> None:
    limiter = RedisRateLimiter(FakeRedis(), limit=2, window_seconds=60)

    assert (await limiter.check_and_consume("a")).allowed is True
    assert (await limiter.check_and_consume("a")).allowed is True
    denied = await limiter.check_and_consume("a")
    assert denied.allowed is False
    assert denied.retry_after_seconds > 0
    assert (await limiter.check_and_consume("b")).allowed is True


@pytest.mark.asyncio
async def test_redis_limiter_fails_closed() -> None:
    limiter = RedisRateLimiter(FakeRedis(fail=True), limit=2, window_seconds=60)
    with pytest.raises(RateLimitBackendError):
        await limiter.check_and_consume("a")
