"""
Global exception handlers.

Ensures every non-2xx response — validation errors, HTTPExceptions, and
unhandled exceptions — comes back in the same `ErrorResponse` shape
defined in schemas/common.py, with the request ID attached so it can be
correlated with server logs.
"""

import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import request_id_ctx_var
from app.schemas.common import ErrorBody, ErrorDetail, ErrorResponse

logger = logging.getLogger("skillproof.errors")


def _error_json(
    code: str,
    message: str,
    status_code: int,
    details: Any = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    """Build the project's standard JSON error response.

    Optional HTTP headers are preserved so exceptions such as 401
    responses can include headers like `WWW-Authenticate`.
    """
    body = ErrorResponse(
        error=ErrorBody(
            code=code,
            message=message,
            details=details,
        ),
        request_id=request_id_ctx_var.get() or None,
    )

    return JSONResponse(
        status_code=status_code,
        content=body.model_dump(mode="json"),
        headers=headers,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all application-level exception handlers."""

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        details = [
            ErrorDetail(
                field=".".join(
                    str(location)
                    for location in error["loc"]
                    if location != "body"
                ),
                message=error["msg"],
            )
            for error in exc.errors()
        ]

        return _error_json(
            code="VALIDATION_ERROR",
            message="Request validation failed.",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        return _error_json(
            code=_code_for_status(exc.status_code),
            message=str(exc.detail),
            status_code=exc.status_code,
            headers=exc.headers,
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        logger.exception(
            "Unhandled exception",
            extra={"path": request.url.path},
        )

        return _error_json(
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected error occurred.",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


def _code_for_status(status_code: int) -> str:
    """Map HTTP status codes to stable application error codes."""
    mapping = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        409: "CONFLICT",
        413: "PAYLOAD_TOO_LARGE",
        415: "UNSUPPORTED_MEDIA_TYPE",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMITED",
        502: "BAD_GATEWAY",
    }

    return mapping.get(status_code, "ERROR")