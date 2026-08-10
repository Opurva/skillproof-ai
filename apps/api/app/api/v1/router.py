"""Aggregates all /api/v1 endpoint routers."""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    career,
    evidence,
    github,
    health,
    resumes,
    users,
)

api_v1_router = APIRouter()

api_v1_router.include_router(health.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(github.router)
api_v1_router.include_router(resumes.router)
api_v1_router.include_router(career.router)
api_v1_router.include_router(evidence.router)