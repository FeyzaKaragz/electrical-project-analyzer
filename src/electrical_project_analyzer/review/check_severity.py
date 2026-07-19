from enum import StrEnum


class CheckSeverity(StrEnum):
    """Severity levels produced by engineering checks."""

    PASS = "PASS"
    WARNING = "WARNING"
    ERROR = "ERROR"
    REVIEW = "REVIEW"
