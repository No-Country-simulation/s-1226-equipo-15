from __future__ import annotations

import sys
from contextvars import ContextVar
from datetime import UTC, datetime
from logging import Formatter, LogRecord, StreamHandler, getLogger
from typing import Any

_RESERVED = frozenset(LogRecord.__dict__) | {"color_message", "message", "asctime"}

request_id_ctx: ContextVar[str | None] = ContextVar("request_id_ctx", default=None)

_HANDLER_MARK = "_json_handler"


class JsonFormatter(Formatter):
    def format(self, record: LogRecord) -> str:
        import json

        record.message = record.getMessage()
        payload: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.message,
            "request_id": request_id_ctx.get(),
        }
        for key, val in record.__dict__.items():
            if key not in _RESERVED:
                payload[key] = val
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str, ensure_ascii=False)


def configure_logging(level: str) -> None:
    """Idempotente: reemplaza solo el handler JSON previo en el root logger."""
    root = getLogger()
    root.setLevel(level)

    handler = StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    setattr(handler, _HANDLER_MARK, True)

    root.handlers = [h for h in root.handlers if not getattr(h, _HANDLER_MARK, False)]
    root.addHandler(handler)

    for name in ("uvicorn", "uvicorn.error"):
        lg = getLogger(name)
        lg.handlers.clear()
        lg.propagate = True

    getLogger("uvicorn.access").disabled = True
