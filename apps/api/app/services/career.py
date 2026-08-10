"""Skill-gap and role-readiness intelligence engine."""

import re
import uuid
from typing import Any

from app.models.resume import Resume
from app.schemas.career import (
    CareerAnalysisResponse,
    CareerScoreBreakdown,
    CareerRoleRead,
    SkillEvidence,
)


ROLE_CATALOGUE: dict[str, dict[str, Any]] = {
    "data-analyst": {
        "name": "Data Analyst",
        "description": (
            "Analyze business data, build dashboards, identify trends "
            "and communicate actionable insights."
        ),
        "essential_skills": [
            "Python",
            "SQL",
            "Excel",
            "Pandas",
            "Data Analysis",
            "Power BI",
        ],
        "bonus_skills": [
            "Tableau",
            "NumPy",
            "PostgreSQL",
            "Machine Learning",
            "Git",
        ],
    },

    "data-scientist": {
        "name": "Data Scientist",
        "description": (
            "Build statistical and machine-learning solutions from "
            "structured and unstructured data."
        ),
        "essential_skills": [
            "Python",
            "SQL",
            "Pandas",
            "NumPy",
            "Machine Learning",
            "Scikit-learn",
            "Data Science",
        ],
        "bonus_skills": [
            "TensorFlow",
            "PyTorch",
            "NLP",
            "Docker",
            "Git",
            "PostgreSQL",
        ],
    },

    "ml-engineer": {
        "name": "Machine Learning Engineer",
        "description": (
            "Develop, deploy and maintain machine-learning systems "
            "for production environments."
        ),
        "essential_skills": [
            "Python",
            "Machine Learning",
            "Scikit-learn",
            "Git",
            "Docker",
            "REST API",
        ],
        "bonus_skills": [
            "FastAPI",
            "TensorFlow",
            "PyTorch",
            "PostgreSQL",
            "Redis",
            "AWS",
            "Kubernetes",
        ],
    },

    "backend-developer": {
        "name": "Backend Developer",
        "description": (
            "Build secure APIs, databases and server-side application "
            "logic for scalable products."
        ),
        "essential_skills": [
            "Python",
            "SQL",
            "Git",
            "REST API",
            "PostgreSQL",
            "FastAPI",
        ],
        "bonus_skills": [
            "Docker",
            "Redis",
            "AWS",
            "Linux",
            "Django",
            "Flask",
        ],
    },

    "full-stack-developer": {
        "name": "Full Stack Developer",
        "description": (
            "Develop complete web applications across frontend, "
            "backend and database layers."
        ),
        "essential_skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Git",
            "SQL",
        ],
        "bonus_skills": [
            "Next.js",
            "Node.js",
            "FastAPI",
            "PostgreSQL",
            "Docker",
            "Tailwind CSS",
        ],
    },

    "software-engineer": {
        "name": "Software Engineer",
        "description": (
            "Design and build reliable software using programming, "
            "problem solving and engineering practices."
        ),
        "essential_skills": [
            "Python",
            "Git",
            "SQL",
            "REST API",
        ],
        "bonus_skills": [
            "Docker",
            "PostgreSQL",
            "Java",
            "C++",
            "JavaScript",
            "Linux",
        ],
    },
}


class CareerRoleNotFoundError(Exception):
    """Raised when the requested target role is unsupported."""


def list_roles() -> list[CareerRoleRead]:
    """Return all supported competition-demo target roles."""

    return [
        CareerRoleRead(
            id=role_id,
            name=data["name"],
            description=data["description"],
            essential_skills=data["essential_skills"],
            bonus_skills=data["bonus_skills"],
        )
        for role_id, data in ROLE_CATALOGUE.items()
    ]


def normalize_role_id(value: str) -> str:
    """Normalize human-friendly role input into a catalogue key."""

    normalized = re.sub(
        r"[^a-z0-9]+",
        "-",
        value.strip().lower(),
    ).strip("-")

    aliases = {
        "data-analyst": "data-analyst",
        "data-analysis": "data-analyst",

        "data-scientist": "data-scientist",
        "data-science": "data-scientist",

        "machine-learning-engineer": "ml-engineer",
        "machine-learning": "ml-engineer",
        "ml-engineer": "ml-engineer",

        "backend": "backend-developer",
        "backend-developer": "backend-developer",

        "full-stack": "full-stack-developer",
        "fullstack": "full-stack-developer",
        "full-stack-developer": "full-stack-developer",

        "software-engineer": "software-engineer",
        "sde": "software-engineer",
        "software-developer": "software-engineer",
    }

    role_id = aliases.get(
        normalized,
        normalized,
    )

    if role_id not in ROLE_CATALOGUE:
        raise CareerRoleNotFoundError(
            f"Unsupported target role: {value}"
        )

    return role_id


def analyze_career_readiness(
    resume: Resume,
    target_role: str,
) -> CareerAnalysisResponse:
    """Compare resume evidence against target-role requirements."""

    role_id = normalize_role_id(target_role)
    role = ROLE_CATALOGUE[role_id]

    detected_skills = {
        skill.casefold(): skill
        for skill in resume.skills
    }

    essential_skills: list[str] = role["essential_skills"]
    bonus_skills: list[str] = role["bonus_skills"]

    matched_essential = [
        skill
        for skill in essential_skills
        if skill.casefold() in detected_skills
    ]

    missing_essential = [
        skill
        for skill in essential_skills
        if skill.casefold() not in detected_skills
    ]

    matched_bonus = [
        skill
        for skill in bonus_skills
        if skill.casefold() in detected_skills
    ]

    essential_coverage = _percentage(
        len(matched_essential),
        len(essential_skills),
    )

    bonus_coverage = _percentage(
        len(matched_bonus),
        len(bonus_skills),
    )

    resume_quality = max(
        0,
        min(int(resume.ats_score), 100),
    )

    # Target role readiness intentionally prioritizes critical skills.
    #
    # 70% = essential role skill coverage
    # 15% = supporting/bonus skill coverage
    # 15% = overall resume quality
    final_score = round(
        essential_coverage * 0.70
        + bonus_coverage * 0.15
        + resume_quality * 0.15
    )

    final_score = max(
        0,
        min(final_score, 100),
    )

    readiness_level = _readiness_level(
        final_score
    )

    evidence = _build_skill_evidence(
        essential_skills,
        bonus_skills,
        matched_essential,
        matched_bonus,
    )

    strengths = _build_strengths(
        matched_essential=matched_essential,
        matched_bonus=matched_bonus,
        resume=resume,
        score=final_score,
    )

    gaps = _build_gaps(
        missing_essential,
        resume,
    )

    recommendations = _build_recommendations(
        missing_essential,
        resume,
        final_score,
    )

    next_steps = _build_next_steps(
        missing_essential,
        role["name"],
    )

    return CareerAnalysisResponse(
        resume_id=resume.id,
        target_role_id=role_id,
        target_role=role["name"],
        readiness_score=final_score,
        readiness_level=readiness_level,
        matched_skills=matched_essential,
        missing_essential_skills=missing_essential,
        matched_bonus_skills=matched_bonus,
        skill_evidence=evidence,
        score_breakdown=CareerScoreBreakdown(
            essential_skill_coverage=essential_coverage,
            bonus_skill_coverage=bonus_coverage,
            resume_quality=resume_quality,
            final_score=final_score,
        ),
        strengths=strengths,
        gaps=gaps,
        recommendations=recommendations,
        next_steps=next_steps,
    )


def _percentage(
    matched: int,
    total: int,
) -> int:
    if total == 0:
        return 100

    return round(
        matched / total * 100
    )


def _readiness_level(
    score: int,
) -> str:
    if score >= 85:
        return "Strong Match"

    if score >= 70:
        return "Job Ready"

    if score >= 50:
        return "Developing"

    return "Needs Foundation"


def _build_skill_evidence(
    essential: list[str],
    bonus: list[str],
    matched_essential: list[str],
    matched_bonus: list[str],
) -> list[SkillEvidence]:

    matched_essential_set = set(
        matched_essential
    )
    matched_bonus_set = set(
        matched_bonus
    )

    evidence: list[SkillEvidence] = []

    for skill in essential:
        evidence.append(
            SkillEvidence(
                skill=skill,
                status=(
                    "matched"
                    if skill in matched_essential_set
                    else "missing"
                ),
                importance="essential",
            )
        )

    for skill in bonus:
        evidence.append(
            SkillEvidence(
                skill=skill,
                status=(
                    "bonus"
                    if skill in matched_bonus_set
                    else "missing"
                ),
                importance="bonus",
            )
        )

    return evidence


def _build_strengths(
    *,
    matched_essential: list[str],
    matched_bonus: list[str],
    resume: Resume,
    score: int,
) -> list[str]:

    strengths: list[str] = []

    if matched_essential:
        strengths.append(
            "Resume demonstrates core role skills: "
            + ", ".join(
                matched_essential[:5]
            )
            + "."
        )

    if matched_bonus:
        strengths.append(
            "Additional supporting skills strengthen the profile: "
            + ", ".join(
                matched_bonus[:4]
            )
            + "."
        )

    if resume.ats_score >= 80:
        strengths.append(
            "Resume structure and ATS readiness are already strong."
        )

    if score >= 85:
        strengths.append(
            "Current profile is a strong match for this target role."
        )

    if not strengths:
        strengths.append(
            "The resume provides an initial foundation that can be improved with targeted skill development."
        )

    return strengths


def _build_gaps(
    missing_essential: list[str],
    resume: Resume,
) -> list[str]:

    gaps: list[str] = []

    if missing_essential:
        gaps.append(
            "Missing evidence for critical role skills: "
            + ", ".join(
                missing_essential
            )
            + "."
        )

    if resume.ats_score < 70:
        gaps.append(
            "Resume presentation reduces overall job-readiness confidence."
        )

    if len(resume.skills) < 6:
        gaps.append(
            "The resume currently demonstrates a limited technical skill range."
        )

    if not gaps:
        gaps.append(
            "No major foundational skill gap was detected from the resume."
        )

    return gaps


def _build_recommendations(
    missing_essential: list[str],
    resume: Resume,
    score: int,
) -> list[str]:

    recommendations: list[str] = []

    for skill in missing_essential[:3]:
        recommendations.append(
            f"Build one demonstrable project using {skill} and add measurable evidence to the resume."
        )

    if resume.ats_score < 85:
        recommendations.append(
            "Strengthen project bullets with measurable outcomes and action verbs."
        )

    if score < 70:
        recommendations.append(
            "Prioritize essential skills before spending time on optional technologies."
        )

    else:
        recommendations.append(
            "Begin applying while strengthening the remaining skill gaps in parallel."
        )

    return recommendations


def _build_next_steps(
    missing_essential: list[str],
    role_name: str,
) -> list[str]:

    if not missing_essential:
        return [
            f"Build one advanced {role_name} portfolio project.",
            "Practice role-specific interview questions.",
            "Apply to internships and entry-level roles.",
        ]

    steps = [
        f"Learn and practice {skill}."
        for skill in missing_essential[:3]
    ]

    steps.append(
        f"Build a {role_name} project combining the newly learned skills."
    )

    steps.append(
        "Update the resume and re-run SkillProof readiness analysis."
    )

    return steps