"""
FastAPI application factory and entrypoint.

Run with:
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestIDMiddleware

settings = get_settings()

configure_logging(level="DEBUG" if settings.app_env == "development" else "INFO")
logger = logging.getLogger("skillproof.main")


def create_app() -> FastAPI:
    app = FastAPI(
        title="SkillProof AI API",
        version=settings.app_version,
        description="Evidence-based learning, portfolio and interview intelligence platform.",
    )

    app.add_middleware(RequestIDMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)

    return app


app = create_app()


@app.on_event("startup")
async def on_startup() -> None:
    logger.info(
        "SkillProof API starting up",
        extra={"app_env": settings.app_env, "app_version": settings.app_version},
    )
