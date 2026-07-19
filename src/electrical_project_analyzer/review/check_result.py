from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity

CheckValue = str | int | float | None


@dataclass(frozen=True, slots=True)
class CheckResult:
    """Result produced by a deterministic engineering check."""

    rule_code: str
    severity: CheckSeverity
    message: str
    page_number: int | None = None
    circuit_name: str | None = None
    actual_value: CheckValue = None
    expected_value: CheckValue = None
    recommendation: str | None = None
