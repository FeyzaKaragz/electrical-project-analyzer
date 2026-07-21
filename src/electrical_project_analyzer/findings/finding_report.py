from collections.abc import Iterable
from dataclasses import dataclass

from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.findings.finding_summary import (
    FindingSummary,
)
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity

SEVERITY_ORDER = {
    CheckSeverity.ERROR: 0,
    CheckSeverity.WARNING: 1,
    CheckSeverity.REVIEW: 2,
    CheckSeverity.PASS: 3,
}

UNKNOWN_PAGE_SORT_VALUE = 1_000_000


def _finding_sort_key(
    finding: EngineeringFinding,
) -> tuple[int, int, str, str]:
    page_number = finding.page_number

    if page_number is None:
        page_number = UNKNOWN_PAGE_SORT_VALUE

    circuit_name = finding.circuit_name or ""

    return (
        SEVERITY_ORDER[finding.severity],
        page_number,
        circuit_name.casefold(),
        finding.rule_code.casefold(),
    )


@dataclass(frozen=True, slots=True)
class FindingReport:
    """Sorted collection of engineering findings and its summary."""

    findings: tuple[EngineeringFinding, ...]
    summary: FindingSummary

    @classmethod
    def from_check_result_groups(
        cls,
        *result_groups: Iterable[CheckResult],
        include_pass: bool = True,
    ) -> "FindingReport":
        """Create one report from multiple check-result groups."""

        findings: list[EngineeringFinding] = []

        for result_group in result_groups:
            for result in result_group:
                finding = EngineeringFinding.from_check_result(result)

                if not include_pass and finding.severity is CheckSeverity.PASS:
                    continue

                findings.append(finding)

        findings.sort(key=_finding_sort_key)

        finding_tuple = tuple(findings)

        return cls(
            findings=finding_tuple,
            summary=FindingSummary.from_findings(finding_tuple),
        )

    @property
    def actionable_findings(
        self,
    ) -> tuple[EngineeringFinding, ...]:
        """Return findings that require engineering attention."""

        return tuple(finding for finding in self.findings if finding.is_actionable)

    def by_severity(
        self,
        severity: CheckSeverity,
    ) -> tuple[EngineeringFinding, ...]:
        """Return findings matching one severity."""

        return tuple(
            finding for finding in self.findings if finding.severity is severity
        )
