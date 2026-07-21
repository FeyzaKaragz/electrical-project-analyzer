from dataclasses import dataclass

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity

FindingValue = str | int | float | None


@dataclass(frozen=True, slots=True)
class EngineeringFinding:
    """Normalized engineering finding created from a check result."""

    rule_code: str
    severity: CheckSeverity
    message: str
    page_number: int | None = None
    circuit_name: str | None = None
    actual_value: FindingValue = None
    expected_value: FindingValue = None
    recommendation: str | None = None

    @classmethod
    def from_check_result(
        cls,
        result: CheckResult,
    ) -> "EngineeringFinding":
        """Create a finding without changing the check result."""

        return cls(
            rule_code=result.rule_code,
            severity=result.severity,
            message=result.message,
            page_number=result.page_number,
            circuit_name=result.circuit_name,
            actual_value=result.actual_value,
            expected_value=result.expected_value,
            recommendation=result.recommendation,
        )

    @property
    def is_actionable(self) -> bool:
        """Return whether the finding requires attention."""

        return self.severity is not CheckSeverity.PASS
