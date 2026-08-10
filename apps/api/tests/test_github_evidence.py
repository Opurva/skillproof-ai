"""Tests for enriched GitHub skill evidence."""

import uuid
from datetime import datetime, timezone

from app.models.github import GitHubRepository
from app.models.resume import Resume
from app.services.evidence import (
    RepositoryEvidence,
    analyze_github_evidence,
)


def _resume() -> Resume:
    now = datetime.now(timezone.utc)

    return Resume(
        id=uuid.uuid4(),
        user_id=uuid.uuid4(),
        filename="resume.pdf",
        file_type="pdf",
        file_size_bytes=1000,
        extracted_text="resume",
        word_count=400,
        ats_score=90,
        skills=[
            "Python",
            "FastAPI",
            "Docker",
            "Machine Learning",
            "Pandas",
        ],
        section_scores={},
        strengths=[],
        weaknesses=[],
        suggestions=[],
        created_at=now,
        updated_at=now,
    )


def _repo(
    *,
    name: str,
    language: str | None,
    description: str,
    topics: list[str] | None = None,
    languages: dict[str, int] | None = None,
    readme: str = "",
) -> RepositoryEvidence:

    now = datetime.now(timezone.utc)

    repository = GitHubRepository(
        id=uuid.uuid4(),
        connection_id=uuid.uuid4(),
        github_repo_id=1,
        name=name,
        full_name=f"user/{name}",
        description=description,
        html_url=f"https://github.com/user/{name}",
        homepage=None,
        primary_language=language,
        stars_count=2,
        forks_count=0,
        watchers_count=0,
        open_issues_count=0,
        is_fork=False,
        is_archived=False,
        topics=topics or [],
        default_branch="main",
        github_created_at=now,
        github_updated_at=now,
        pushed_at=now,
        synced_at=now,
    )

    return RepositoryEvidence(
        repository=repository,
        languages=languages or {},
        readme=readme,
    )


def test_python_is_proven_by_language_breakdown() -> None:

    result = analyze_github_evidence(
        _resume(),
        [
            _repo(
                name="analytics-api",
                language="Python",
                description="Analytics API",
                languages={
                    "Python": 15000,
                    "HTML": 500,
                },
            )
        ],
        "test-user",
    )

    python_result = next(
        skill
        for skill in result.skills
        if skill.skill == "Python"
    )

    assert python_result.proven is True
    assert python_result.evidence_score >= 40


def test_fastapi_is_proven_by_readme() -> None:

    result = analyze_github_evidence(
        _resume(),
        [
            _repo(
                name="backend",
                language="Python",
                description="Backend project",
                readme=(
                    "This API is built using FastAPI "
                    "and PostgreSQL."
                ),
            )
        ],
        "test-user",
    )

    skill = next(
        item
        for item in result.skills
        if item.skill == "FastAPI"
    )

    assert skill.evidence_score >= 30
    assert skill.evidence_reasons


def test_docker_is_detected_from_readme() -> None:

    result = analyze_github_evidence(
        _resume(),
        [
            _repo(
                name="deployment-project",
                language="Python",
                description="Production application",
                readme=(
                    "Run the application using Docker "
                    "Compose and the provided Dockerfile."
                ),
            )
        ],
        "test-user",
    )

    docker = next(
        skill
        for skill in result.skills
        if skill.skill == "Docker"
    )

    assert docker.evidence_score >= 30


def test_multiple_repositories_increase_confidence() -> None:

    result = analyze_github_evidence(
        _resume(),
        [
            _repo(
                name="ml-one",
                language="Python",
                description="Machine learning prediction",
                readme="Machine learning model using scikit-learn.",
            ),
            _repo(
                name="ml-two",
                language="Python",
                description="Predictive maintenance ML project",
                readme="Machine learning predictive maintenance system.",
            ),
        ],
        "test-user",
    )

    ml = next(
        skill
        for skill in result.skills
        if skill.skill == "Machine Learning"
    )

    assert len(ml.repositories) == 2
    assert ml.evidence_score >= 70


def test_no_evidence_remains_zero() -> None:

    result = analyze_github_evidence(
        _resume(),
        [],
        "test-user",
    )

    assert result.overall_evidence_score == 0
    assert "Docker" in result.evidence_gaps