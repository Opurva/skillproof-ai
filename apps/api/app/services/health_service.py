"""
Health service.

Per the layering rule ("do not put business logic directly inside API
routes"), the /health and /readiness endpoints stay one line each and
delegate here. This is the module later features (e.g. a future
`/readiness` check that also verifies an LLM provider key is configured)
would extend.
"""

from app.core.config import get_settings
from app.db.session import check_database_connectivity
from app.schemas.health import DependencyStatus, HealthResponse, ReadinessResponse
from app.utils.redis_client import check_redis_connectivity

settings = get_settings()


def get_liveness() -> HealthResponse:
    """Build the liveness response. No I/O — process being able to answer is the check."""
    return HealthResponse(service=settings.app_name, version=settings.app_version)


async def get_readiness() -> ReadinessResponse:
    """Build the readiness response by probing PostgreSQL and Redis.

    Both checks run regardless of whether the other fails, and neither
    check is allowed to raise (see check_database_connectivity /
    check_redis_connectivity) — this function always returns a valid
    ReadinessResponse, never an exception.
    """
    db_healthy = await check_database_connectivity()
    redis_healthy = await check_redis_connectivity()

    dependencies = [
        DependencyStatus(name="postgresql", status="healthy" if db_healthy else "unhealthy"),
        DependencyStatus(name="redis", status="healthy" if redis_healthy else "unhealthy"),
    ]

    overall_status = "ready" if all(d.status == "healthy" for d in dependencies) else "degraded"

    return ReadinessResponse(
        status=overall_status,
        service=settings.app_name,
        version=settings.app_version,
        dependencies=dependencies,
    )
