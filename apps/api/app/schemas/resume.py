"""Pydantic schemas for resume intelligence."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ResumeSummary(BaseModel):
    """Resume information used in lists and dashboards."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    file_type: str
    file_size_bytes: int
    word_count: int
    ats_score: int

    skills: list[str]
    section_scores: dict[str, Any]

    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]

    created_at: datetime
    updated_at: datetime


class ResumeRead(ResumeSummary):
    """Complete resume analysis including extracted text."""

    extracted_text: str