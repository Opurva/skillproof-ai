"""Domain exceptions for resume intelligence."""


class ResumeNotFoundError(Exception):
    """Raised when a resume does not exist for the current user."""


class ResumeUnsupportedFileError(Exception):
    """Raised when an uploaded file is not PDF or DOCX."""


class ResumeTooLargeError(Exception):
    """Raised when an uploaded resume exceeds the allowed size."""


class ResumeExtractionError(Exception):
    """Raised when useful text cannot be extracted from the resume."""