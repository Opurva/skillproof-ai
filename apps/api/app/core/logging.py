"""
Structured logging configuration using only the Python standard library.

Emits one JSON object per log line, which is straightforward to ingest in
Docker/Cloud logging pipelines later without pulling in an extra dependency
(rule: avoid unnecessary dependencies). Request IDs are injected by the
request-ID middleware (see core/middleware.py) via a contextvar and picked
up here automatically when present.

Explicitly never logs request bodies, headers, or credentials — only
metadata (path, method, status, duration, request id).
"""

import json
import logging
import sys
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Dict

# Populated per-request by the RequestIDMiddleware; empty outside a request.
request_id_ctx_var: ContextVar[str] = ContextVar("request_id", default="")


class JSONFormatter(logging.Formatter):
    """Formats log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        payload: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        request_id = request_id_ctx_var.get()
        if request_id:
            payload["request_id"] = request_id

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        # Allow callers to pass extra structured fields via `logger.info(msg, extra={...})`.
        reserved = set(logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys())
        for key, value in record.__dict__.items():
            if key not in reserved and key not in payload:
                payload[key] = value

        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure the root logger to emit structured JSON to stdout.

    Idempotent — safe to call multiple times (e.g. once at app startup and
    once again in a Celery worker process) without duplicating handlers.
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Avoid duplicate handlers if this is called more than once in the same process.
    root_logger.handlers = []

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root_logger.addHandler(handler)

    # Quiet noisy third-party loggers down to WARNING unless the app itself is in DEBUG.
    for noisy_logger in ("uvicorn.access", "sqlalchemy.engine"):
        logging.getLogger(noisy_logger).setLevel(
            logging.WARNING if level != "DEBUG" else logging.INFO
        )
