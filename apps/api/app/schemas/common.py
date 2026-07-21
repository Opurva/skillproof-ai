"""
Standard response envelope shapes shared by every endpoint in the API.

Design intent: keep this thin. A single generic `ErrorResponse` for all
failure cases, and *no* mandatory success envelope — most endpoints return
their resource schema directly (e.g. `HealthResponse`, and later
`UserResponse`, `ResumeResponse`, etc.) so the frontend doesn't have to
unwrap a `{ data: ... }` wrapper on every single call. Wrapping only
happens where it earns its keep: paginated list endpoints (added in later
modules) and errors.
"""

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    """A single machine-readable error detail (e.g. one failed field validation)."""

    field: Optional[str] = Field(
        default=None, description="Name of the field this error relates to, if any."
    )
    message: str = Field(description="Human-readable explanation of the error.")


class ErrorResponse(BaseModel):
    """Standard error envelope returned for all non-2xx responses.

    Example:
        {
          "error": {
            "code": "VALIDATION_ERROR",
            "message": "Request validation failed.",
            "details": [{"field": "email", "message": "not a valid email address"}]
          },
          "request_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6"
        }
    """

    error: "ErrorBody"
    request_id: Optional[str] = Field(
        default=None, description="Correlates this error with server-side logs."
    )


class ErrorBody(BaseModel):
    code: str = Field(description="Stable machine-readable error code, e.g. NOT_FOUND.")
    message: str = Field(description="Human-readable summary of what went wrong.")
    details: Optional[List[ErrorDetail]] = Field(
        default=None, description="Optional list of field-level or contextual details."
    )


ErrorResponse.model_rebuild()


class PaginatedResponse(BaseModel):
    """Generic pagination envelope, reserved for list endpoints in later modules."""

    items: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int
