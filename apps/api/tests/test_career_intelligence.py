"""Tests for career readiness intelligence."""

import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.resume import ResumeNotFoundError
from app.models.resume import Resume
from app.models.user import User
from app.repositories.resume import ResumeRepository
from app.services.career import (
    CareerRoleNotFoundError,
    analyze_career_readiness,
    list_roles,
    normalize_role_id,
)
from app.services.career_service import CareerService


def _build_user() -> User:
    now = datetime.now(timezone.utc)

    return User(
        id=uuid.uuid4(),
        email="career@example.com",
        username="career_user",
        full_name="Career User",
        hashed_password="fake",
        bio=None,
        location=None,
        linkedin_url=None,
        website_url=None,
        avatar_url=None,
        github_username=None,
        is_active=True,
        is_verified=False,
        role="user",
        plan="free",
        last_login=None,
        created_at=now,
        updated_at=now,
    )


def _build_resume(
    user: User,
) -> Resume:

    now = datetime.now(timezone.utc)

    return Resume(
        id=uuid.uuid4(),
        user_id=user.id,
        filename="resume.pdf",
        file_type="pdf",
        file_size_bytes=5000,
        extracted_text="Sample resume",
        word_count=450,
        ats_score=90,
        skills=[
            "Python",
            "SQL",
            "Excel",
            "Pandas",
            "Data Analysis",
            "Power BI",
            "NumPy",
            "Git",
        ],
        section_scores={},
        strengths=[],
        weaknesses=[],
        suggestions=[],
        created_at=now,
        updated_at=now,
    )


def test_role_catalogue_is_available() -> None:
    roles = list_roles()

    role_ids = {
        role.id
        for role in roles
    }

    assert "data-analyst" in role_ids
    assert "data-scientist" in role_ids
    assert "ml-engineer" in role_ids


def test_role_alias_normalization() -> None:
    assert normalize_role_id(
        "Data Analyst"
    ) == "data-analyst"

    assert normalize_role_id(
        "SDE"
    ) == "software-engineer"


def test_invalid_role_is_rejected() -> None:
    with pytest.raises(
        CareerRoleNotFoundError
    ):
        normalize_role_id(
            "Astronaut Wizard"
        )


def test_data_analyst_readiness_detects_strong_match() -> None:
    user = _build_user()
    resume = _build_resume(user)

    result = analyze_career_readiness(
        resume,
        "data-analyst",
    )

    assert result.target_role == "Data Analyst"

    assert result.readiness_score >= 80

    assert "Python" in result.matched_skills

    assert "SQL" in result.matched_skills

    assert not result.missing_essential_skills


def test_missing_skills_reduce_score() -> None:
    user = _build_user()

    resume = _build_resume(user)

    resume.skills = [
        "Python"
    ]

    result = analyze_career_readiness(
        resume,
        "Data Scientist",
    )

    assert result.readiness_score < 70

    assert result.missing_essential_skills


def test_breakdown_matches_final_score() -> None:
    user = _build_user()
    resume = _build_resume(user)

    result = analyze_career_readiness(
        resume,
        "Data Analyst",
    )

    assert (
        result.score_breakdown.final_score
        == result.readiness_score
    )


def test_analysis_produces_action_plan() -> None:
    user = _build_user()
    resume = _build_resume(user)

    resume.skills = [
        "Python",
        "SQL",
    ]

    result = analyze_career_readiness(
        resume,
        "Data Analyst",
    )

    assert result.recommendations
    assert result.next_steps
    assert result.gaps


@pytest.mark.asyncio
async def test_career_service_fetches_users_resume() -> None:
    session = AsyncMock(
        spec=AsyncSession
    )

    repository = AsyncMock(
        spec=ResumeRepository
    )

    user = _build_user()
    resume = _build_resume(user)

    repository.get_for_user.return_value = (
        resume
    )

    service = CareerService(
        session=session,
        resume_repository=repository,
    )

    result = await service.analyze(
        user=user,
        resume_id=resume.id,
        target_role="Data Analyst",
    )

    repository.get_for_user.assert_awaited_once_with(
        resume.id,
        user.id,
    )

    assert result.target_role == "Data Analyst"


@pytest.mark.asyncio
async def test_career_service_blocks_missing_resume() -> None:
    session = AsyncMock(
        spec=AsyncSession
    )

    repository = AsyncMock(
        spec=ResumeRepository
    )

    repository.get_for_user.return_value = None

    service = CareerService(
        session=session,
        resume_repository=repository,
    )

    with pytest.raises(
        ResumeNotFoundError
    ):
        await service.analyze(
            user=_build_user(),
            resume_id=uuid.uuid4(),
            target_role="Data Analyst",
        )