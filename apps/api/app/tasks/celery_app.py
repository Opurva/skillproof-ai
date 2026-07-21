"""
Celery application foundation.

No product tasks exist yet (Module 0 scope). This module exists purely to
prove the worker boots, connects to Redis as both broker and result
backend, and can execute a task end-to-end (see tasks/ping.py).

Run the worker with:
    celery -A app.tasks.celery_app worker --loglevel=info
"""

from celery import Celery

from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging(level="DEBUG" if settings.app_env == "development" else "INFO")

celery_app = Celery(
    "skillproof",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

# Explicitly import task modules so Celery registers them at worker startup.
# (autodiscover_tasks() defaults to looking for a `tasks.py` module per package,
# which doesn't match our one-file-per-task-group layout — explicit imports are
# more predictable here.) Product task modules will be appended to this import
# block in later modules.
from app.tasks import ping  # noqa: E402,F401
