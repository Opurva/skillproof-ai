"""Domain exceptions for GitHub integration."""


class GitHubUserNotFoundError(Exception):
    """Raised when a requested public GitHub account does not exist."""

    def __init__(self, username: str) -> None:
        super().__init__(
            f"GitHub user '{username}' was not found."
        )
        self.username = username


class GitHubNotConnectedError(Exception):
    """Raised when GitHub operations require a saved connection."""

    def __init__(self) -> None:
        super().__init__("No GitHub account is connected.")


class GitHubAPIError(Exception):
    """Raised when GitHub cannot complete an API request."""

    def __init__(
        self,
        message: str = "GitHub API request failed.",
    ) -> None:
        super().__init__(message)