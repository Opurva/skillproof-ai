"""Protected GitHub connection and synchronization endpoints."""

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_current_user
from app.db.session import get_db
from app.exceptions.github import (
    GitHubAPIError,
    GitHubNotConnectedError,
    GitHubUserNotFoundError,
)
from app.models.user import User
from app.schemas.github import (
    GitHubConnectRequest,
    GitHubConnectionRead,
    GitHubConnectionStatus,
    GitHubRepositoryRead,
    GitHubSyncResponse,
)
from app.services.github import GitHubService

router = APIRouter(
    prefix="/github",
    tags=["github"],
)


def get_github_service(
    session: AsyncSession = Depends(get_db),
) -> GitHubService:
    return GitHubService(session)


def _translate_github_error(exc: Exception) -> HTTPException:
    if isinstance(exc, GitHubUserNotFoundError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="GitHub user was not found.",
        )

    if isinstance(exc, GitHubNotConnectedError):
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No GitHub account is connected.",
        )

    return HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail="GitHub could not complete the request.",
    )


@router.post(
    "/connect",
    response_model=GitHubSyncResponse,
    status_code=status.HTTP_200_OK,
)
async def connect_github(
    payload: GitHubConnectRequest,
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    github_service: Annotated[
        GitHubService,
        Depends(get_github_service),
    ],
) -> GitHubSyncResponse:
    try:
        connection, count = await github_service.connect(
            current_user,
            payload.username,
        )
    except (
        GitHubUserNotFoundError,
        GitHubAPIError,
    ) as exc:
        raise _translate_github_error(exc) from exc

    return GitHubSyncResponse(
        connection=GitHubConnectionRead.model_validate(
            connection
        ),
        repositories_synced=count,
    )


@router.get(
    "/status",
    response_model=GitHubConnectionStatus,
)
async def github_status(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    github_service: Annotated[
        GitHubService,
        Depends(get_github_service),
    ],
) -> GitHubConnectionStatus:
    connection = await github_service.get_status(current_user)

    return GitHubConnectionStatus(
        connected=connection is not None,
        connection=(
            GitHubConnectionRead.model_validate(connection)
            if connection is not None
            else None
        ),
    )


@router.post(
    "/sync",
    response_model=GitHubSyncResponse,
)
async def sync_github(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    github_service: Annotated[
        GitHubService,
        Depends(get_github_service),
    ],
) -> GitHubSyncResponse:
    try:
        connection, count = await github_service.sync(
            current_user
        )
    except (
        GitHubNotConnectedError,
        GitHubUserNotFoundError,
        GitHubAPIError,
    ) as exc:
        raise _translate_github_error(exc) from exc

    return GitHubSyncResponse(
        connection=GitHubConnectionRead.model_validate(
            connection
        ),
        repositories_synced=count,
    )


@router.get(
    "/repositories",
    response_model=list[GitHubRepositoryRead],
)
async def list_github_repositories(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    github_service: Annotated[
        GitHubService,
        Depends(get_github_service),
    ],
) -> list[GitHubRepositoryRead]:
    try:
        repositories = await github_service.list_repositories(
            current_user
        )
    except GitHubNotConnectedError as exc:
        raise _translate_github_error(exc) from exc

    return [
        GitHubRepositoryRead.model_validate(repository)
        for repository in repositories
    ]


@router.delete(
    "/disconnect",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def disconnect_github(
    current_user: Annotated[
        User,
        Depends(get_current_user),
    ],
    github_service: Annotated[
        GitHubService,
        Depends(get_github_service),
    ],
) -> Response:
    try:
        await github_service.disconnect(current_user)
    except GitHubNotConnectedError as exc:
        raise _translate_github_error(exc) from exc

    return Response(status_code=status.HTTP_204_NO_CONTENT)