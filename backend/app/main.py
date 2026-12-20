from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from logging import getLogger

from fastapi import FastAPI
from redis.asyncio import Redis

from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestContextMiddleware
from app.core.rate_limit import RedisRateLimiter
from app.db.session import create_engine, create_session_factory
from app.schemas.errors import ErrorResponse

_logger = getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    resolved = settings or get_settings()
    configure_logging(resolved.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
        engine = create_engine(resolved)
        app.state.session_factory = create_session_factory(engine)
        redis_client = Redis.from_url(resolved.redis_url)
        app.state.redis = redis_client
        app.state.rate_limiter = RedisRateLimiter(
            client=redis_client,
            limit=resolved.rate_limit_per_minute,
            window_seconds=resolved.rate_limit_window_seconds,
            key_prefix=resolved.rate_limit_redis_prefix,
        )
        _logger.info(
            "app_started",
            extra={"environment": resolved.app_env, "version": resolved.app_version},
        )
        try:
            yield
        finally:
            await app.state.redis.aclose()
            await engine.dispose()
            _logger.info("app_stopped")

    app = FastAPI(
        title="AI Learning Mentor API",
        version=resolved.app_version,
        lifespan=lifespan,
        responses={
            422: {"model": ErrorResponse, "description": "Error de validación"},
            500: {"model": ErrorResponse, "description": "Error interno del servidor"},
        },
    )
    app.state.settings = resolved
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)
    app.include_router(api_router)
    return app
