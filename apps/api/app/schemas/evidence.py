"""Schemas for resume-vs-GitHub skill evidence."""

import uuid
from typing import Literal

from pydantic import BaseModel, Field


class GitHubEvidenceRequest(BaseModel):
    """Analyze one resume against the current user's synced GitHub repositories."""

    resume_id: uuid.UUID


class SkillEvidenceDetail(BaseModel):
    """Evidence result for a single claimed resume skill."""

    skill: str
    claimed: bool = True
    proven: bool
    evidence_score: int = Field(ge=0, le=100)

    evidence_level: Literal[
        "No Evidence",
        "Weak Evidence",
        "Moderate Evidence",
        "Strong Evidence",
    ]

    repositories: list[str]
    evidence_reasons: list[str]


class GitHubEvidenceResponse(BaseModel):
    """Complete GitHub evidence analysis."""

    resume_id: uuid.UUID
    github_username: str

    overall_evidence_score: int = Field(
        ge=0,
        le=100,
    )

    claimed_skills_count: int
    proven_skills_count: int

    strong_skills: list[str]
    evidence_gaps: list[str]

    skills: list[SkillEvidenceDetail]

    summary: str