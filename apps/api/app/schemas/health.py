"""Response schemas for the /health and /readiness endpoints."""

from typing import Literal

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Liveness response — confirms the process is up. No dependency checks."""

    status: Literal["healthy"] = "healthy"
    service: str = Field(examples=["skillproof-api"])
    version: str = Field(examples=["0.1.0"])


class DependencyStatus(BaseModel):
    """Status of a single downstream dependency (database or Redis)."""

    name: str = Field(examples=["postgresql", "redis"])
    status: Literal["healthy", "unhealthy"]


class ReadinessResponse(BaseModel):
    """Readiness response — reports whether the service can actually serve traffic.

    `status` is "ready" only when every dependency is healthy; otherwise
    "degraded". The endpoint itself always returns HTTP 200 with this body
    (never a 5xx) so orchestrators/dashboards get a structured answer
    rather than a crash — callers should inspect `status` and
    `dependencies`, not the HTTP status code, to decide readiness.
    """

    status: Literal["ready", "degraded"]
    service: str
    version: str
    dependencies: list[DependencyStatus]
