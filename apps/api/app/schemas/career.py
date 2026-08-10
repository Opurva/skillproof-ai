"""Schemas for career readiness and skill-gap analysis."""

import uuid
from typing import Literal

from pydantic import BaseModel, Field


class CareerRoleRead(BaseModel):
    """A target role available for readiness analysis."""

    id: str
    name: str
    description: str
    essential_skills: list[str]
    bonus_skills: list[str]


class CareerAnalysisRequest(BaseModel):
    """Input for career readiness analysis."""

    resume_id: uuid.UUID
    target_role: str = Field(
        min_length=1,
        max_length=100,
    )


class SkillEvidence(BaseModel):
    """Skill and whether the uploaded resume provides evidence for it."""

    skill: str
    status: Literal["matched", "missing", "bonus"]
    importance: Literal["essential", "bonus"]


class CareerScoreBreakdown(BaseModel):
    """Explainable components of the final readiness score."""

    essential_skill_coverage: int
    bonus_skill_coverage: int
    resume_quality: int
    final_score: int


class CareerAnalysisResponse(BaseModel):
    """Complete target-role readiness analysis."""

    resume_id: uuid.UUID

    target_role_id: str
    target_role: str

    readiness_score: int
    readiness_level: Literal[
        "Needs Foundation",
        "Developing",
        "Job Ready",
        "Strong Match",
    ]

    matched_skills: list[str]
    missing_essential_skills: list[str]
    matched_bonus_skills: list[str]

    skill_evidence: list[SkillEvidence]

    score_breakdown: CareerScoreBreakdown

    strengths: list[str]
    gaps: list[str]
    recommendations: list[str]
    next_steps: list[str]