from electrical_project_analyzer.findings.finding_report import (
    FindingReport,
)
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


def make_result(
    rule_code: str,
    severity: CheckSeverity,
    page_number: int | None,
    circuit_name: str | None,
) -> CheckResult:
    return CheckResult(
        rule_code=rule_code,
        severity=severity,
        message=f"Result for {rule_code}.",
        page_number=page_number,
        circuit_name=circuit_name,
    )


def test_finding_report_combines_result_groups() -> None:
    motor_results = [
        make_result(
            "MOTOR_DATA_001",
            CheckSeverity.PASS,
            3,
            "ODS-1000 Pump",
        ),
        make_result(
            "VFD_CURRENT_001",
            CheckSeverity.ERROR,
            4,
            "ODS-2000 Pump",
        ),
    ]
    cable_results = [
        make_result(
            "CABLE_VOLTAGE_DROP_001",
            CheckSeverity.WARNING,
            5,
            "Cooling Pump",
        ),
    ]

    report = FindingReport.from_check_result_groups(
        motor_results,
        cable_results,
    )

    assert report.summary.total_count == 3
    assert len(report.findings) == 3


def test_finding_report_sorts_by_severity() -> None:
    results = [
        make_result(
            "PASS_RULE",
            CheckSeverity.PASS,
            1,
            "Circuit A",
        ),
        make_result(
            "REVIEW_RULE",
            CheckSeverity.REVIEW,
            1,
            "Circuit A",
        ),
        make_result(
            "WARNING_RULE",
            CheckSeverity.WARNING,
            1,
            "Circuit A",
        ),
        make_result(
            "ERROR_RULE",
            CheckSeverity.ERROR,
            1,
            "Circuit A",
        ),
    ]

    report = FindingReport.from_check_result_groups(results)

    assert [finding.severity for finding in report.findings] == [
        CheckSeverity.ERROR,
        CheckSeverity.WARNING,
        CheckSeverity.REVIEW,
        CheckSeverity.PASS,
    ]


def test_findings_with_same_severity_sort_by_page() -> None:
    results = [
        make_result(
            "ERROR_PAGE_5",
            CheckSeverity.ERROR,
            5,
            "Circuit B",
        ),
        make_result(
            "ERROR_PAGE_2",
            CheckSeverity.ERROR,
            2,
            "Circuit A",
        ),
        make_result(
            "ERROR_UNKNOWN_PAGE",
            CheckSeverity.ERROR,
            None,
            "Circuit C",
        ),
    ]

    report = FindingReport.from_check_result_groups(results)

    assert [finding.rule_code for finding in report.findings] == [
        "ERROR_PAGE_2",
        "ERROR_PAGE_5",
        "ERROR_UNKNOWN_PAGE",
    ]


def test_finding_report_can_exclude_pass_results() -> None:
    results = [
        make_result(
            "PASS_RULE",
            CheckSeverity.PASS,
            1,
            "Circuit A",
        ),
        make_result(
            "ERROR_RULE",
            CheckSeverity.ERROR,
            2,
            "Circuit B",
        ),
    ]

    report = FindingReport.from_check_result_groups(
        results,
        include_pass=False,
    )

    assert len(report.findings) == 1
    assert report.findings[0].rule_code == "ERROR_RULE"
    assert report.summary.pass_count == 0
    assert report.summary.error_count == 1


def test_actionable_findings_exclude_pass_results() -> None:
    results = [
        make_result(
            "PASS_RULE",
            CheckSeverity.PASS,
            1,
            "Circuit A",
        ),
        make_result(
            "WARNING_RULE",
            CheckSeverity.WARNING,
            2,
            "Circuit B",
        ),
        make_result(
            "REVIEW_RULE",
            CheckSeverity.REVIEW,
            3,
            "Circuit C",
        ),
    ]

    report = FindingReport.from_check_result_groups(results)

    assert [finding.rule_code for finding in report.actionable_findings] == [
        "WARNING_RULE",
        "REVIEW_RULE",
    ]


def test_finding_report_filters_by_severity() -> None:
    results = [
        make_result(
            "ERROR_1",
            CheckSeverity.ERROR,
            1,
            "Circuit A",
        ),
        make_result(
            "ERROR_2",
            CheckSeverity.ERROR,
            2,
            "Circuit B",
        ),
        make_result(
            "PASS_1",
            CheckSeverity.PASS,
            3,
            "Circuit C",
        ),
    ]

    report = FindingReport.from_check_result_groups(results)

    errors = report.by_severity(CheckSeverity.ERROR)

    assert [finding.rule_code for finding in errors] == [
        "ERROR_1",
        "ERROR_2",
    ]
