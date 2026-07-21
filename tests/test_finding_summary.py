from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.findings.finding_summary import (
    FindingSummary,
)
from electrical_project_analyzer.review.check_severity import CheckSeverity


def make_finding(
    severity: CheckSeverity,
) -> EngineeringFinding:
    return EngineeringFinding(
        rule_code=f"TEST_{severity.value}",
        severity=severity,
        message="Test finding.",
    )


def test_finding_summary_counts_severities() -> None:
    findings = [
        make_finding(CheckSeverity.PASS),
        make_finding(CheckSeverity.PASS),
        make_finding(CheckSeverity.WARNING),
        make_finding(CheckSeverity.ERROR),
        make_finding(CheckSeverity.REVIEW),
        make_finding(CheckSeverity.REVIEW),
    ]

    summary = FindingSummary.from_findings(findings)

    assert summary.total_count == 6
    assert summary.pass_count == 2
    assert summary.warning_count == 1
    assert summary.error_count == 1
    assert summary.review_count == 2
    assert summary.actionable_count == 4
    assert summary.has_errors is True


def test_empty_finding_summary_contains_zero_counts() -> None:
    summary = FindingSummary.from_findings([])

    assert summary.total_count == 0
    assert summary.pass_count == 0
    assert summary.warning_count == 0
    assert summary.error_count == 0
    assert summary.review_count == 0
    assert summary.actionable_count == 0
    assert summary.has_errors is False


def test_summary_without_errors_reports_no_errors() -> None:
    findings = [
        make_finding(CheckSeverity.PASS),
        make_finding(CheckSeverity.WARNING),
        make_finding(CheckSeverity.REVIEW),
    ]

    summary = FindingSummary.from_findings(findings)

    assert summary.has_errors is False
