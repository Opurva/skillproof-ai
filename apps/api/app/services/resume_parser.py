"""PDF and DOCX text extraction utilities."""

from io import BytesIO

from docx import Document
from pypdf import PdfReader

from app.exceptions.resume import (
    ResumeExtractionError,
    ResumeUnsupportedFileError,
)


SUPPORTED_PDF_TYPES = {
    "application/pdf",
}

SUPPORTED_DOCX_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


def extract_resume_text(
    file_bytes: bytes,
    filename: str,
    content_type: str | None,
) -> tuple[str, str]:
    """Extract text and return `(text, normalized_file_type)`."""

    lower_filename = filename.lower()

    if (
        lower_filename.endswith(".pdf")
        or content_type in SUPPORTED_PDF_TYPES
    ):
        text = _extract_pdf(file_bytes)
        file_type = "pdf"

    elif (
        lower_filename.endswith(".docx")
        or content_type in SUPPORTED_DOCX_TYPES
    ):
        text = _extract_docx(file_bytes)
        file_type = "docx"

    else:
        raise ResumeUnsupportedFileError(
            "Only PDF and DOCX resumes are supported."
        )

    cleaned_text = _clean_text(text)

    if len(cleaned_text) < 40:
        raise ResumeExtractionError(
            "The resume does not contain enough readable text."
        )

    return cleaned_text, file_type


def _extract_pdf(file_bytes: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(file_bytes))

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    except Exception as exc:
        raise ResumeExtractionError(
            "Could not extract text from the PDF resume."
        ) from exc


def _extract_docx(file_bytes: bytes) -> str:
    try:
        document = Document(BytesIO(file_bytes))

        content: list[str] = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                content.append(paragraph.text)

        for table in document.tables:
            for row in table.rows:
                row_text = " ".join(
                    cell.text.strip()
                    for cell in row.cells
                    if cell.text.strip()
                )

                if row_text:
                    content.append(row_text)

        return "\n".join(content)

    except Exception as exc:
        raise ResumeExtractionError(
            "Could not extract text from the DOCX resume."
        ) from exc


def _clean_text(text: str) -> str:
    lines = [
        " ".join(line.split())
        for line in text.splitlines()
    ]

    return "\n".join(
        line
        for line in lines
        if line
    ).strip()