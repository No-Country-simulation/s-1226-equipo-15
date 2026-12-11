from __future__ import annotations

from fastapi.responses import JSONResponse

from app.core.config import Settings
from app.schemas.health import DatabaseHealth, HealthResponse
from app.services.health import HealthService


class HealthController:
    def __init__(self, service: HealthService, settings: Settings) -> None:
        self._service = service
        self._settings = settings

    async def get_health(self) -> JSONResponse:
        report = await self._service.check()
        db_health = DatabaseHealth(
            status="up" if report.database_ok else "down",
            latency_ms=report.database_latency_ms,
        )
        response = HealthResponse(
            status="ok" if report.database_ok else "unavailable",
            service=self._settings.app_name,
            version=self._settings.app_version,
            environment=self._settings.app_env,
            database=db_health,
        )
        status_code = 200 if report.database_ok else 503
        return JSONResponse(
            status_code=status_code,
            content=response.model_dump(mode="json"),
        )
