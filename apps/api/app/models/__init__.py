"""Import every ORM model so Alembic registers all metadata."""

from app.models.github import GitHubConnection, GitHubRepository
from app.models.resume import Resume
from app.models.user import User

__all__ = [
    "User",
    "GitHubConnection",
    "GitHubRepository",
    "Resume",
]