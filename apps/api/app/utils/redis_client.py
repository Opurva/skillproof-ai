"""
Redis connectivity helper.

Kept separate from db/session.py since Redis isn't a SQLAlchemy concern —
this module owns the async Redis client used purely for health probing in
Module 0. Product features that need Redis directly (caching, rate
limiting, etc.) will get their own client wiring in later modules.
"""

import logging

import redis.asyncio as redis_async

from app.core.config import get_settings

logger = logging.getLogger("skillproof.redis")

settings = get_settings()


async def check_redis_connectivity() -> bool:
    """Return True if Redis responds to PING, else False.

    Never raises — used by the readiness endpoint, which must degrade
    gracefully rather than crash when Redis is unavailable.
    """
    client = redis_async.from_url(settings.redis_url, socket_connect_timeout=2)
    try:
        pong = await client.ping()
        return bool(pong)
    except Exception as exc:  # noqa: BLE001 - intentional broad catch for a health probe
        logger.warning("Redis connectivity check failed", extra={"error": str(exc)})
        return False
    finally:
        await client.aclose()
