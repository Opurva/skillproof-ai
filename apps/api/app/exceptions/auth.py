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


class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid.

    The message is deliberately generic so callers do not reveal whether
    the email exists, whether the password was incorrect, or whether the
    account is inactive.
    """

    def __init__(self) -> None:
        super().__init__("Invalid email or password")