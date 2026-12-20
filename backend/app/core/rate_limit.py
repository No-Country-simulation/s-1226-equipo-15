from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from math import ceil
from time import monotonic

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.core.errors import RateLimitBackendError


@dataclass(frozen=True)
class RateLimitResult:
    allowed: bool
    retry_after_seconds: int = 0


class FixedWindowRateLimiter:
    """Ventana deslizante en memoria. Útil en tests y ejecución local."""

    def __init__(self, limit: int, window_seconds: float) -> None:
        if limit < 1 or window_seconds <= 0:
            raise ValueError("limit debe ser >= 1 y window_seconds > 0")
        self._limit = limit
        self._window = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._calls = 0

    async def check_and_consume(self, key: str) -> RateLimitResult:
        now = monotonic()
        hits = self._hits[key]
        while hits and now - hits[0] >= self._window:
            hits.popleft()
        if len(hits) >= self._limit:
            retry = max(1, ceil(self._window - (now - hits[0])))
            return RateLimitResult(allowed=False, retry_after_seconds=retry)
        hits.append(now)
        self._calls += 1
        if self._calls % 1000 == 0:
            self._prune(now)
        return RateLimitResult(allowed=True)

    def _prune(self, now: float) -> None:
        for key, hits in list(self._hits.items()):
            while hits and now - hits[0] >= self._window:
                hits.popleft()
            if not hits:
                del self._hits[key]


class RedisRateLimiter:
    """Contador por clave en Redis, compartido entre workers.

    Si Redis falla, se cierra el paso (fail closed): mejor rechazar una
    petición que dejar de aplicar el límite.
    """

    def __init__(
        self,
        client: Redis,
        limit: int,
        window_seconds: float,
        key_prefix: str = "rl:api-key:",
    ) -> None:
        if limit < 1 or window_seconds <= 0:
            raise ValueError("limit debe ser >= 1 y window_seconds > 0")
        self._client = client
        self._limit = limit
        self._window = max(1, ceil(window_seconds))
        self._prefix = key_prefix

    async def check_and_consume(self, key: str) -> RateLimitResult:
        redis_key = f"{self._prefix}{key}"
        try:
            count = await self._client.incr(redis_key)
            if count == 1 or await self._client.ttl(redis_key) < 0:
                await self._client.expire(redis_key, self._window)
            if count > self._limit:
                ttl = await self._client.ttl(redis_key)
                return RateLimitResult(
                    allowed=False,
                    retry_after_seconds=max(1, ttl if ttl > 0 else 1),
                )
        except RedisError as exc:
            raise RateLimitBackendError() from exc
        return RateLimitResult(allowed=True)
