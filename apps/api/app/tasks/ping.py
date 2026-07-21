"""
A single trivial task that proves the Celery worker is wired up correctly:
it imports cleanly, registers with the app, and can execute end-to-end
against the Redis broker/backend. Real background jobs (resume parsing,
GitHub sync, etc.) arrive in later modules.
"""

from app.tasks.celery_app import celery_app


@celery_app.task(name="skillproof.ping")
def ping() -> str:
    """Return "pong" — used to manually verify the worker executes tasks."""
    return "pong"
