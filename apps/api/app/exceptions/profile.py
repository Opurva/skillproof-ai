"""Domain exceptions for user-profile operations."""


class UsernameAlreadyExistsError(Exception):
    """Raised when a requested username is already taken."""

    def __init__(self, username: str) -> None:
        super().__init__(
            f"The username '{username}' is already in use."
        )
        self.username = username