"""Resume claim vs GitHub repository evidence engine."""

from dataclasses import dataclass

from app.models.github import GitHubRepository
from app.models.resume import Resume
from app.schemas.evidence import (
    GitHubEvidenceResponse,
    SkillEvidenceDetail,
)


SKILL_ALIASES: dict[str, set[str]] = {
    "Python": {"python"},
    "JavaScript": {"javascript", "node.js", "nodejs"},
    "TypeScript": {"typescript"},
    "React": {"react", "reactjs", "react.js"},
    "Next.js": {"next.js", "nextjs"},
    "FastAPI": {"fastapi", "fast api"},
    "Django": {"django"},
    "Flask": {"flask"},

    "SQL": {
        "sql",
        "database",
        "relational database",
    },
    "PostgreSQL": {
        "postgresql",
        "postgres",
        "psycopg",
        "asyncpg",
    },
    "MySQL": {"mysql"},
    "MongoDB": {"mongodb", "mongo"},
    "Redis": {"redis"},

    "Docker": {
        "docker",
        "dockerfile",
        "docker compose",
        "docker-compose",
        "containerized",
        "containerisation",
        "containerization",
    },

    "Machine Learning": {
        "machine learning",
        "predictive model",
        "prediction model",
        "classification",
        "regression",
        "random forest",
        "xgboost",
        "predictive maintenance",
    },

    "Scikit-learn": {
        "scikit-learn",
        "sklearn",
    },

    "TensorFlow": {"tensorflow"},
    "PyTorch": {"pytorch", "torch"},
    "Pandas": {"pandas"},
    "NumPy": {"numpy"},
    "Matplotlib": {"matplotlib"},

    "Data Analysis": {
        "data analysis",
        "data analytics",
        "analytics",
        "eda",
        "exploratory data analysis",
        "dashboard",
    },

    "Data Science": {
        "data science",
        "datascience",
    },

    "Power BI": {
        "power bi",
        "powerbi",
    },

    "Tableau": {"tableau"},
    "Streamlit": {"streamlit"},

    "Git": {
        "git",
        "version control",
    },

    "GitHub": {"github"},

    "REST API": {
        "rest api",
        "restful api",
        "api endpoint",
        "api endpoints",
        "fastapi",
        "django rest",
        "flask api",
    },

    "HTML": {"html"},
    "CSS": {"css"},
    "Bootstrap": {"bootstrap"},
    "Tailwind CSS": {
        "tailwind",
        "tailwindcss",
    },

    "Java": {"java"},
    "C++": {"c++", "cpp"},
    "Linux": {"linux"},
    "AWS": {"aws", "amazon web services"},
    "Kubernetes": {"kubernetes", "k8s"},
}


LANGUAGE_MATCHES: dict[str, set[str]] = {
    "Python": {"python"},
    "JavaScript": {"javascript"},
    "TypeScript": {"typescript"},
    "Java": {"java"},
    "C++": {"c++"},
    "HTML": {"html"},
    "CSS": {"css"},
}


@dataclass
class RepositoryEvidence:
    """Evidence collected from one GitHub repository."""

    repository: GitHubRepository
    languages: dict[str, int]
    readme: str


def analyze_github_evidence(
    resume: Resume,
    repositories: list[RepositoryEvidence],
    github_username: str,
) -> GitHubEvidenceResponse:
    """Compare resume skills with enriched GitHub project evidence."""

    skill_results: list[SkillEvidenceDetail] = []

    proven_skills: list[str] = []
    strong_skills: list[str] = []
    evidence_gaps: list[str] = []

    for skill in resume.skills:
        result = _analyze_skill(
            skill=skill,
            repositories=repositories,
        )

        skill_results.append(result)

        if result.proven:
            proven_skills.append(skill)

        if result.evidence_score >= 70:
            strong_skills.append(skill)

        if result.evidence_score < 40:
            evidence_gaps.append(skill)

    overall_score = _calculate_overall_score(
        skill_results
    )

    if not resume.skills:
        summary = (
            "No resume skills were available for GitHub evidence comparison."
        )

    elif overall_score >= 80:
        summary = (
            "GitHub provides strong project evidence for most technical "
            "skills claimed on the resume."
        )

    elif overall_score >= 60:
        summary = (
            "GitHub provides good supporting evidence for many resume "
            "skills, with some claims requiring stronger project proof."
        )

    elif overall_score >= 40:
        summary = (
            "GitHub validates part of the resume skill set, but several "
            "claims still lack visible public project evidence."
        )

    else:
        summary = (
            "The current public GitHub portfolio provides limited visible "
            "evidence for the complete set of technical skills claimed "
            "on the resume."
        )

    return GitHubEvidenceResponse(
        resume_id=resume.id,
        github_username=github_username,
        overall_evidence_score=overall_score,
        claimed_skills_count=len(resume.skills),
        proven_skills_count=len(proven_skills),
        strong_skills=strong_skills,
        evidence_gaps=evidence_gaps,
        skills=skill_results,
        summary=summary,
    )


def _analyze_skill(
    *,
    skill: str,
    repositories: list[RepositoryEvidence],
) -> SkillEvidenceDetail:

    aliases = {
        alias.casefold()
        for alias in SKILL_ALIASES.get(
            skill,
            {skill},
        )
    }

    matched_repositories: list[str] = []
    reasons: list[str] = []

    total_score = 0

    for item in repositories:
        repository = item.repository

        repo_score = 0
        repo_reasons: list[str] = []

        metadata = " ".join(
            [
                repository.name or "",
                repository.full_name or "",
                repository.description or "",
                " ".join(
                    repository.topics or []
                ),
            ]
        ).casefold()

        readme = (
            item.readme or ""
        ).casefold()

        # 1. Repository metadata evidence
        matching_metadata_aliases = [
            alias
            for alias in aliases
            if alias in metadata
        ]

        if matching_metadata_aliases:
            repo_score += 20

            repo_reasons.append(
                "repository name, description or topics mention "
                f"{matching_metadata_aliases[0]}"
            )

        # 2. README evidence
        matching_readme_aliases = [
            alias
            for alias in aliases
            if alias in readme
        ]

        if matching_readme_aliases:
            repo_score += 30

            repo_reasons.append(
                "README documents use of "
                f"{matching_readme_aliases[0]}"
            )

        # 3. Language evidence
        expected_languages = LANGUAGE_MATCHES.get(
            skill,
            set(),
        )

        detected_languages = {
            language.casefold()
            for language in item.languages
        }

        if (
            expected_languages
            and detected_languages.intersection(
                expected_languages
            )
        ):
            repo_score += 45

            matched_language = next(
                language
                for language in item.languages
                if language.casefold()
                in expected_languages
            )

            repo_reasons.append(
                f"repository contains {matched_language} source code"
            )

        # 4. Primary language fallback
        if (
            repository.primary_language
            and repository.primary_language.casefold()
            in expected_languages
        ):
            repo_score = max(
                repo_score,
                40,
            )

            if not any(
                "source code" in reason
                for reason in repo_reasons
            ):
                repo_reasons.append(
                    "GitHub identifies "
                    f"{repository.primary_language} "
                    "as the repository's primary language"
                )

        if repo_score > 0:
            matched_repositories.append(
                repository.name
            )

            total_score += min(
                repo_score,
                70,
            )

            reasons.append(
                f"{repository.name}: "
                + "; ".join(repo_reasons)
            )

    evidence_score = _aggregate_skill_score(
        total_score=total_score,
        repository_count=len(
            matched_repositories
        ),
    )

    return SkillEvidenceDetail(
        skill=skill,
        claimed=True,
        proven=evidence_score >= 40,
        evidence_score=evidence_score,
        evidence_level=_evidence_level(
            evidence_score
        ),
        repositories=sorted(
            set(matched_repositories)
        ),
        evidence_reasons=reasons[:5],
    )


def _aggregate_skill_score(
    *,
    total_score: int,
    repository_count: int,
) -> int:
    if repository_count == 0:
        return 0

    # Multiple independent repositories increase confidence.
    diversity_bonus = min(
        max(
            repository_count - 1,
            0,
        ) * 10,
        30,
    )

    return min(
        total_score + diversity_bonus,
        100,
    )


def _calculate_overall_score(
    skill_results: list[SkillEvidenceDetail],
) -> int:
    if not skill_results:
        return 0

    return round(
        sum(
            result.evidence_score
            for result in skill_results
        )
        / len(skill_results)
    )


def _evidence_level(
    score: int,
) -> str:
    if score >= 75:
        return "Strong Evidence"

    if score >= 50:
        return "Moderate Evidence"

    if score >= 25:
        return "Weak Evidence"

    return "No Evidence"