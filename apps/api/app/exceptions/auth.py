"""Domain-specific exceptions for authentication use cases.

These are plain Python exceptions with no dependency on FastAPI —
translating them into HTTP responses is the router's job (see
app/api/v1/endpoints/auth.py), not the service's or repository's.
"""


class DuplicateEmailError(Exception):
    """Raised when registering a user with an email that is already taken."""

    def __init__(self, email: str) -> None:
        super().__init__(f"A user with email '{email}' already exists.")
        self.email = email
