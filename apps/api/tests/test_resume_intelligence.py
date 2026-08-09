"""Tests for Resume Intelligence."""

import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.endpoints.auth import get_current_user
from app.api.v1.endpoints.resumes import get_resume_service
from app.exceptions.resume import ResumeNotFoundError
from app.main import app
from app.models.resume import Resume
from app.models.user import User
from app.repositories.resume import ResumeRepository
from app.services.resume import ResumeService
from app.services.resume_analysis import (
    analyze_resume,
    extract_skills,
)


SAMPLE_RESUME_TEXT = """
Opurva Saini
opurva@example.com
9876543210
https://github.com/opurva

TECHNICAL SKILLS
Python, SQL, FastAPI, PostgreSQL, Docker, Git, Machine Learning, Pandas

PROJECTS
Developed an AI predictive maintenance application using Python and
machine learning.
Improved failure detection accuracy by 18%.
Built and deployed a Streamlit analytics dashboard.

EDUCATION
Bachelor of Computer Applications

EXPERIENCE
Developed data analytics workflows and automated reporting processes.

CERTIFICATIONS
Data Analytics Certification
"""


def _build_user() -> User:
    now = datetime.now(timezone.utc)

    return User(
        id=uuid.uuid4(),
        email="resume@example.com",
        username="resume_user",
        full_name="Resume User",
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
        extracted_text=SAMPLE_RESUME_TEXT,
        word_count=100,
        ats_score=80,
        skills=["Python", "SQL"],
        section_scores={
            "structure": 20,
            "impact": 20,
            "skills": 20,
            "readability": 10,
            "contact": 10,
        },
        strengths=["Strong technical profile."],
        weaknesses=[],
        suggestions=[],
        created_at=now,
        updated_at=now,
    )


def test_skill_extraction_detects_core_skills() -> None:
    skills = extract_skills(
        SAMPLE_RESUME_TEXT
    )

    assert "Python" in skills
    assert "SQL" in skills
    assert "FastAPI" in skills
    assert "PostgreSQL" in skills
    assert "Docker" in skills
    assert "Machine Learning" in skills


def test_resume_analysis_generates_score() -> None:
    result = analyze_resume(
        SAMPLE_RESUME_TEXT
    )

    assert 0 <= result["ats_score"] <= 100
    assert result["skills"]
    assert result["section_scores"]
    assert result["strengths"]
    assert isinstance(
        result["suggestions"],
        list,
    )


def test_resume_analysis_detects_sections() -> None:
    result = analyze_resume(
        SAMPLE_RESUME_TEXT
    )

    assert result["section_scores"]["structure"] >= 20


@pytest.mark.asyncio
async def test_resume_service_returns_not_found() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=ResumeRepository)

    repository.get_for_user.return_value = None

    service = ResumeService(
        session=session,
        repository=repository,
    )

    user = _build_user()

    with pytest.raises(ResumeNotFoundError):
        await service.get_resume(
            user,
            uuid.uuid4(),
        )


@pytest.mark.asyncio
async def test_resume_service_lists_user_resumes() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = AsyncMock(spec=ResumeRepository)

    user = _build_user()
    resume = _build_resume(user)

    repository.list_for_user.return_value = [
        resume
    ]

    service = ResumeService(
        session=session,
        repository=repository,
    )

    result = await service.list_resumes(user)

    assert len(result) == 1
    assert result[0].user_id == user.id


class _FakeResumeService:
    def __init__(
        self,
        resume: Resume | None = None,
        not_found: bool = False,
    ) -> None:
        self.resume = resume
        self.not_found = not_found

    async def list_resumes(
        self,
        user: User,
    ):
        if self.resume is None:
            return []

        return [self.resume]

    async def get_resume(
        self,
        user: User,
        resume_id: uuid.UUID,
    ) -> Resume:
        if self.not_found:
            raise ResumeNotFoundError()

        assert self.resume is not None
        return self.resume

    async def delete_resume(
        self,
        user: User,
        resume_id: uuid.UUID,
    ) -> None:
        if self.not_found:
            raise ResumeNotFoundError()


@pytest.fixture
def resume_endpoint_overrides():
    user = _build_user()

    app.dependency_overrides[
        get_current_user
    ] = lambda: user

    def apply(
        fake_service: _FakeResumeService,
    ) -> User:
        app.dependency_overrides[
            get_resume_service
        ] = lambda: fake_service

        return user

    yield apply

    app.dependency_overrides.pop(
        get_current_user,
        None,
    )

    app.dependency_overrides.pop(
        get_resume_service,
        None,
    )


@pytest.mark.asyncio
async def test_list_resume_endpoint(
    client: AsyncClient,
    resume_endpoint_overrides,
) -> None:
    user = _build_user()
    resume = _build_resume(user)

    resume_endpoint_overrides(
        _FakeResumeService(resume)
    )

    response = await client.get(
        "/api/v1/resumes"
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body) == 1
    assert body[0]["filename"] == "resume.pdf"
    assert "extracted_text" not in body[0]


@pytest.mark.asyncio
async def test_resume_detail_endpoint(
    client: AsyncClient,
    resume_endpoint_overrides,
) -> None:
    user = _build_user()
    resume = _build_resume(user)

    resume_endpoint_overrides(
        _FakeResumeService(resume)
    )

    response = await client.get(
        f"/api/v1/resumes/{resume.id}"
    )

    assert response.status_code == 200

    body = response.json()

    assert body["ats_score"] == 80
    assert body["extracted_text"]


@pytest.mark.asyncio
async def test_resume_not_found_returns_404(
    client: AsyncClient,
    resume_endpoint_overrides,
) -> None:
    resume_endpoint_overrides(
        _FakeResumeService(
            not_found=True
        )
    )

    response = await client.get(
        f"/api/v1/resumes/{uuid.uuid4()}"
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_resume_returns_204(
    client: AsyncClient,
    resume_endpoint_overrides,
) -> None:
    user = _build_user()
    resume = _build_resume(user)

    resume_endpoint_overrides(
        _FakeResumeService(resume)
    )

    response = await client.delete(
        f"/api/v1/resumes/{resume.id}"
    )

    assert response.status_code == 204