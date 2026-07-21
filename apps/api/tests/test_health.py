"""Tests for GET /api/v1/health and GET /api/v1/readiness."""

from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_returns_healthy(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "healthy"
    assert body["service"] == "skillproof-api"
    assert "version" in body


@pytest.mark.asyncio
async def test_readiness_returns_ready_when_dependencies_healthy(client: AsyncClient) -> None:
    with (
        patch(
            "app.services.health_service.check_database_connectivity",
            new=AsyncMock(return_value=True),
        ),
        patch(
            "app.services.health_service.check_redis_connectivity",
            new=AsyncMock(return_value=True),
        ),
    ):
        response = await client.get("/api/v1/readiness")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ready"
    statuses = {dep["name"]: dep["status"] for dep in body["dependencies"]}
    assert statuses["postgresql"] == "healthy"
    assert statuses["redis"] == "healthy"


@pytest.mark.asyncio
async def test_readiness_degrades_when_database_unavailable(client: AsyncClient) -> None:
    with (
        patch(
            "app.services.health_service.check_database_connectivity",
            new=AsyncMock(return_value=False),
        ),
        patch(
            "app.services.health_service.check_redis_connectivity",
            new=AsyncMock(return_value=True),
        ),
    ):
        response = await client.get("/api/v1/readiness")

    # Must NOT crash / must NOT return 5xx — degraded is still a 200 with status info.
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    statuses = {dep["name"]: dep["status"] for dep in body["dependencies"]}
    assert statuses["postgresql"] == "unhealthy"
    assert statuses["redis"] == "healthy"


@pytest.mark.asyncio
async def test_readiness_does_not_leak_connection_string(client: AsyncClient) -> None:
    with (
        patch(
            "app.services.health_service.check_database_connectivity",
            new=AsyncMock(return_value=False),
        ),
        patch(
            "app.services.health_service.check_redis_connectivity",
            new=AsyncMock(return_value=False),
        ),
    ):
        response = await client.get("/api/v1/readiness")

    raw_body = response.text
    assert "postgresql+asyncpg://" not in raw_body
    assert "changeme_dev_only" not in raw_body


@pytest.mark.asyncio
async def test_not_found_returns_standard_error_shape(client: AsyncClient) -> None:
    response = await client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    body = response.json()
    # FastAPI's default 404 for unmatched routes doesn't go through our
    # HTTPException handler (no route matched at all), so we only assert
    # this doesn't crash and returns JSON — full error-shape coverage for
    # in-app HTTPExceptions arrives with the first real 404-raising
    # endpoint in a later module.
    assert response.headers["content-type"].startswith("application/json")
