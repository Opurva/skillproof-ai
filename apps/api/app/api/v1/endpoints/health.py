"""GET /api/v1/health and GET /api/v1/readiness."""

from fastapi import APIRouter

from app.schemas.health import HealthResponse, ReadinessResponse
from app.services import health_service

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness probe",
    description="Confirms the API process is running. Does not check dependencies.",
)
def health() -> HealthResponse:
    return health_service.get_liveness()


@router.get(
    "/readiness",
    response_model=ReadinessResponse,
    summary="Readiness probe",
    description=(
        "Checks PostgreSQL and Redis connectivity. Always returns HTTP 200; "
        "inspect the `status` field ('ready' vs 'degraded') to determine "
        "actual readiness. Never exposes connection strings or credentials."
    ),
)
async def readiness() -> ReadinessResponse:
    return await health_service.get_readiness()
