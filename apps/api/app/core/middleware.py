"""
Request-ID middleware.

Assigns a UUID4 to every incoming request (or reuses an inbound
`X-Request-ID` header, so upstream proxies/load balancers can propagate
their own trace ID), stores it in a contextvar so the logging formatter can
attach it to every log line emitted while handling that request, and
echoes it back in the response headers so clients can correlate errors
with server-side logs.
"""

import time
import uuid
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.logging import request_id_ctx_var

import logging

logger = logging.getLogger("skillproof.request")


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Attaches a request ID to every request/response and logs basic access info."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        incoming_id = request.headers.get("X-Request-ID")
        request_id = incoming_id if incoming_id else str(uuid.uuid4())
        token = request_id_ctx_var.set(request_id)

        start_time = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            logger.exception(
                "Unhandled exception while processing request",
                extra={
                    "path": request.url.path,
                    "method": request.method,
                    "duration_ms": duration_ms,
                },
            )
            raise
        else:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            response.headers["X-Request-ID"] = request_id
            logger.info(
                "Request handled",
                extra={
                    "path": request.url.path,
                    "method": request.method,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                },
            )
            return response
        finally:
            request_id_ctx_var.reset(token)
