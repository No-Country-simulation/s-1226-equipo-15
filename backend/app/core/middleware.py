from __future__ import annotations

import re
import time
import uuid
from logging import getLogger
from typing import Any

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.errors import internal_error_response
from app.core.logging import request_id_ctx

_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,128}$")
_logger_error = getLogger("app.error")
_logger_access = getLogger("app.access")


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # Resolver request_id
        headers: dict[bytes, bytes] = dict(scope.get("headers", []))
        raw_id = headers.get(b"x-request-id", b"").decode("latin-1")
        request_id = raw_id if _REQUEST_ID_RE.match(raw_id) else uuid.uuid4().hex

        state: dict[str, Any] = scope.setdefault("state", {})
        state["request_id"] = request_id
        token = request_id_ctx.set(request_id)

        start = time.perf_counter()
        status_code = 500
        response_started = False

        async def send_wrapper(message: Any) -> None:
            nonlocal status_code, response_started
            if message["type"] == "http.response.start":
                response_started = True
                status_code = message["status"]
                headers_mut = MutableHeaders(scope=message)
                headers_mut["X-Request-ID"] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception:
            _logger_error.exception("unhandled_exception")
            if response_started:
                raise
            response = internal_error_response(request_id)
            await response(scope, receive, send)
            status_code = 500
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000, 1)
            path = scope.get("path", "")
            method = scope.get("method", "")
            _logger_access.info(
                "request_completed",
                extra={
                    "method": method,
                    "path": path,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                },
            )
            request_id_ctx.reset(token)
