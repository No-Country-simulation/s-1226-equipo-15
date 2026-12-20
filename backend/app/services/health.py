from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from logging import getLogger
from typing import Protocol, runtime_checkable

_logger = getLogger(__name__)


@runtime_checkable
class SupportsPing(Protocol):
    async def ping(self) -> None: ...


@dataclass(frozen=True)
class HealthReport:
    database_ok: bool
    database_latency_ms: float | None


class HealthService:
    def __init__(self, repository: SupportsPing, db_timeout_seconds: float) -> None:
        self._repo = repository
        self._timeout = db_timeout_seconds

    async def check(self) -> HealthReport:
        start = time.perf_counter()
        try:
            await asyncio.wait_for(self._repo.ping(), timeout=self._timeout)
        except Exception as exc:  # noqa: BLE001 - cualquier fallo de DB es "down"
            _logger.warning(
                "health_db_check_failed",
                extra={"error_type": type(exc).__name__},
            )
            return HealthReport(database_ok=False, database_latency_ms=None)
        latency = round((time.perf_counter() - start) * 1000, 1)
        return HealthReport(database_ok=True, database_latency_ms=latency)
