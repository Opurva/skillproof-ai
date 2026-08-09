"""Deterministic resume intelligence and ATS-style analysis engine."""

import re
from typing import Any


_SKILL_PATTERNS: dict[str, str] = {
    "Python": r"\bpython\b",
    "Java": r"\bjava\b",
    "C++": r"(?<!\w)c\+\+(?!\w)",
    "C#": r"(?<!\w)c#(?!\w)",
    "JavaScript": r"\bjavascript\b|\bjs\b",
    "TypeScript": r"\btypescript\b",
    "React": r"\breact(?:\.js)?\b",
    "Next.js": r"\bnext\.?js\b",
    "Node.js": r"\bnode\.?js\b",
    "Express": r"\bexpress(?:\.js)?\b",
    "FastAPI": r"\bfastapi\b",
    "Django": r"\bdjango\b",
    "Flask": r"\bflask\b",
    "HTML": r"\bhtml5?\b",
    "CSS": r"\bcss3?\b",
    "Bootstrap": r"\bbootstrap\b",
    "Tailwind CSS": r"\btailwind(?:\s+css)?\b",
    "SQL": r"\bsql\b",
    "MySQL": r"\bmysql\b",
    "PostgreSQL": r"\bpostgres(?:ql)?\b",
    "MongoDB": r"\bmongodb\b",
    "Redis": r"\bredis\b",
    "Docker": r"\bdocker\b",
    "Kubernetes": r"\bkubernetes\b|\bk8s\b",
    "AWS": r"\baws\b|\bamazon web services\b",
    "Azure": r"\bazure\b",
    "Google Cloud": r"\bgcp\b|\bgoogle cloud\b",
    "Git": r"\bgit\b",
    "GitHub": r"\bgithub\b",
    "Pandas": r"\bpandas\b",
    "NumPy": r"\bnumpy\b",
    "Matplotlib": r"\bmatplotlib\b",
    "Scikit-learn": r"\bscikit[- ]learn\b|\bsklearn\b",
    "TensorFlow": r"\btensorflow\b",
    "PyTorch": r"\bpytorch\b",
    "Machine Learning": r"\bmachine learning\b",
    "Deep Learning": r"\bdeep learning\b",
    "NLP": r"\bnlp\b|\bnatural language processing\b",
    "Data Science": r"\bdata science\b",
    "Data Analysis": r"\bdata analys(?:is|t|ytics)\b",
    "Power BI": r"\bpower\s*bi\b",
    "Tableau": r"\btableau\b",
    "Excel": r"\bexcel\b",
    "Streamlit": r"\bstreamlit\b",
    "REST API": r"\brest(?:ful)?\s+api\b|\brest api\b",
    "Linux": r"\blinux\b",
}


_SECTION_PATTERNS: dict[str, tuple[str, ...]] = {
    "experience": (
        "experience",
        "work experience",
        "professional experience",
        "internship",
    ),
    "education": (
        "education",
        "academic background",
        "academics",
    ),
    "skills": (
        "skills",
        "technical skills",
        "technologies",
    ),
    "projects": (
        "projects",
        "academic projects",
        "personal projects",
    ),
    "certifications": (
        "certifications",
        "certificates",
        "achievements",
    ),
}


_ACTION_VERBS = {
    "built",
    "developed",
    "created",
    "implemented",
    "designed",
    "optimized",
    "improved",
    "automated",
    "analyzed",
    "managed",
    "led",
    "deployed",
    "reduced",
    "increased",
    "integrated",
    "engineered",
    "trained",
    "achieved",
}


def analyze_resume(text: str) -> dict[str, Any]:
    """Generate deterministic ATS-style resume intelligence."""

    lower_text = text.lower()
    word_count = len(text.split())

    skills = extract_skills(text)
    sections_present = detect_sections(lower_text)

    structure_score = min(
        len(sections_present) * 5,
        25,
    )

    impact_score = _calculate_impact_score(
        text,
        lower_text,
    )

    skills_score = min(
        len(skills) * 4,
        25,
    )

    readability_score = _calculate_readability_score(
        word_count
    )

    contact_score = _calculate_contact_score(text)

    ats_score = min(
        structure_score
        + impact_score
        + skills_score
        + readability_score
        + contact_score,
        100,
    )

    section_scores = {
        "structure": structure_score,
        "impact": impact_score,
        "skills": skills_score,
        "readability": readability_score,
        "contact": contact_score,
    }

    strengths, weaknesses, suggestions = _build_feedback(
        sections_present=sections_present,
        skills=skills,
        word_count=word_count,
        impact_score=impact_score,
        contact_score=contact_score,
        ats_score=ats_score,
    )

    return {
        "word_count": word_count,
        "ats_score": ats_score,
        "skills": skills,
        "section_scores": section_scores,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
    }


def extract_skills(text: str) -> list[str]:
    """Extract known technical skills from resume text."""

    lower_text = text.lower()

    detected = [
        skill
        for skill, pattern in _SKILL_PATTERNS.items()
        if re.search(
            pattern,
            lower_text,
            flags=re.IGNORECASE,
        )
    ]

    return sorted(detected)


def detect_sections(text: str) -> set[str]:
    """Detect common resume sections."""

    detected: set[str] = set()

    for section_name, aliases in _SECTION_PATTERNS.items():
        if any(alias in text for alias in aliases):
            detected.add(section_name)

    return detected


def _calculate_impact_score(
    text: str,
    lower_text: str,
) -> int:
    quantified_patterns = re.findall(
        r"\b\d+(?:\.\d+)?%|\b\d+\+|\b₹?\$?\d{2,}\b",
        text,
    )

    action_count = sum(
        1
        for verb in _ACTION_VERBS
        if re.search(
            rf"\b{re.escape(verb)}\b",
            lower_text,
        )
    )

    quantified_score = min(
        len(quantified_patterns) * 4,
        13,
    )

    action_score = min(
        action_count * 2,
        12,
    )

    return quantified_score + action_score


def _calculate_readability_score(
    word_count: int,
) -> int:
    if 300 <= word_count <= 900:
        return 15

    if 200 <= word_count <= 1200:
        return 12

    if 120 <= word_count <= 1500:
        return 8

    return 4


def _calculate_contact_score(text: str) -> int:
    score = 0

    if re.search(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        text,
    ):
        score += 4

    if re.search(
        r"(?:\+91[\s-]?)?[6-9]\d{9}",
        text,
    ):
        score += 3

    if any(
        keyword in text.lower()
        for keyword in (
            "linkedin.com",
            "github.com",
            "portfolio",
            "http://",
            "https://",
        )
    ):
        score += 3

    return min(score, 10)


def _build_feedback(
    *,
    sections_present: set[str],
    skills: list[str],
    word_count: int,
    impact_score: int,
    contact_score: int,
    ats_score: int,
) -> tuple[list[str], list[str], list[str]]:
    strengths: list[str] = []
    weaknesses: list[str] = []
    suggestions: list[str] = []

    if len(sections_present) >= 4:
        strengths.append(
            "Resume has a strong overall section structure."
        )
    else:
        weaknesses.append(
            "Important resume sections are missing or unclear."
        )
        suggestions.append(
            "Use clear headings for Skills, Projects, Education and Experience."
        )

    if len(skills) >= 6:
        strengths.append(
            "Resume demonstrates a broad technical skill set."
        )
    else:
        weaknesses.append(
            "Technical skills are not strongly represented."
        )
        suggestions.append(
            "Add relevant tools, technologies and technical skills used in real projects."
        )

    if impact_score >= 15:
        strengths.append(
            "Resume uses action-oriented and measurable achievement language."
        )
    else:
        weaknesses.append(
            "Experience and project descriptions lack measurable impact."
        )
        suggestions.append(
            "Use action verbs and quantify results using percentages, counts, time saved or performance improvements."
        )

    if contact_score >= 7:
        strengths.append(
            "Professional contact and profile information is easy to identify."
        )
    else:
        weaknesses.append(
            "Professional contact links are incomplete."
        )
        suggestions.append(
            "Add email, phone number and LinkedIn/GitHub or portfolio links."
        )

    if word_count < 200:
        weaknesses.append(
            "Resume may be too brief to demonstrate sufficient evidence."
        )
        suggestions.append(
            "Add concise project, internship or achievement details that demonstrate your skills."
        )

    elif word_count > 1200:
        weaknesses.append(
            "Resume may be too long for fast recruiter scanning."
        )
        suggestions.append(
            "Reduce repetitive content and prioritize high-impact evidence."
        )

    else:
        strengths.append(
            "Resume length is suitable for recruiter scanning."
        )

    if ats_score >= 80:
        strengths.insert(
            0,
            "Resume shows strong ATS readiness."
        )

    elif ats_score < 60:
        suggestions.insert(
            0,
            "Improve structure, measurable achievements and skill evidence to increase ATS readiness."
        )

    return (
        _deduplicate(strengths),
        _deduplicate(weaknesses),
        _deduplicate(suggestions),
    )


def _deduplicate(items: list[str]) -> list[str]:
    return list(dict.fromkeys(items))