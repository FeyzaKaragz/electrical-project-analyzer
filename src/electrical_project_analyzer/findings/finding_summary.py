from collections.abc import Iterable
from dataclasses import dataclass

from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.review.check_severity import CheckSeverity


@dataclass(frozen=True, slots=True)
class FindingSummary:
    """Severity counts for an engineering finding report."""

    total_count: int
    pass_count: int
    warning_count: int
    error_count: int
    review_count: int

    @classmethod
    def from_findings(
        cls,
        findings: Iterable[EngineeringFinding],
    ) -> "FindingSummary":
        """Count findings by severity."""

        counts = {
            CheckSeverity.PASS: 0,
            CheckSeverity.WARNING: 0,
            CheckSeverity.ERROR: 0,
            CheckSeverity.REVIEW: 0,
        }

        for finding in findings:
            counts[finding.severity] += 1

        return cls(
            total_count=sum(counts.values()),
            pass_count=counts[CheckSeverity.PASS],
            warning_count=counts[CheckSeverity.WARNING],
            error_count=counts[CheckSeverity.ERROR],
            review_count=counts[CheckSeverity.REVIEW],
        )

    @property
    def actionable_count(self) -> int:
        """Return the number of non-PASS findings."""

        return self.warning_count + self.error_count + self.review_count

    @property
    def has_errors(self) -> bool:
        """Return whether at least one ERROR finding exists."""

        return self.error_count > 0
