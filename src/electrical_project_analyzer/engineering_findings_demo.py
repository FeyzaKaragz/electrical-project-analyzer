from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.findings.finding_report import (
    FindingReport,
)
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity


def print_finding(
    finding: EngineeringFinding,
) -> None:
    """Print one normalized engineering finding."""

    print(
        f"[{finding.severity.value}] "
        f"{finding.rule_code}"
    )

    if finding.page_number is not None:
        print(f"  Page: {finding.page_number}")

    if finding.circuit_name is not None:
        print(f"  Circuit: {finding.circuit_name}")

    print(f"  Message: {finding.message}")

    if finding.actual_value is not None:
        print(f"  Actual: {finding.actual_value}")

    if finding.expected_value is not None:
        print(f"  Expected: {finding.expected_value}")

    if finding.recommendation is not None:
        print(
            f"  Recommendation: "
            f"{finding.recommendation}"
        )

    print()


def create_demo_result_groups(
) -> tuple[
    list[CheckResult],
    list[CheckResult],
    list[CheckResult],
]:
    """Create representative results from Sessions 16 to 18."""

    motor_results = [
        CheckResult(
            rule_code="MOTOR_DATA_001",
            severity=CheckSeverity.PASS,
            message="Required motor data is available.",
            page_number=3,
            circuit_name="ODS-1000 Pump",
        ),
        CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=(
                "VFD rated current is lower than "
                "motor rated current."
            ),
            page_number=4,
            circuit_name="ODS-2000 Pump",
            actual_value="10.00 A",
            expected_value=">= 13.55 A",
            recommendation="Review the VFD selection.",
        ),
    ]

    cable_results = [
        CheckResult(
            rule_code="CABLE_VOLTAGE_DROP_001",
            severity=CheckSeverity.WARNING,
            message=(
                "Approximate voltage drop exceeds "
                "the configured limit."
            ),
            page_number=5,
            circuit_name="Water Cooling Loop Pump",
            actual_value="3.80%",
            expected_value="<= 3.00%",
            recommendation=(
                "Review the cable section and length."
            ),
        ),
        CheckResult(
            rule_code="CABLE_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Cable ampacity cannot be determined "
                "because installation data is missing."
            ),
            page_number=6,
            circuit_name="Auxiliary Pump",
            recommendation=(
                "Enter the installation method and "
                "correction factors."
            ),
        ),
    ]

    protection_results = [
        CheckResult(
            rule_code="RCD_TYPE_001",
            severity=CheckSeverity.ERROR,
            message=(
                "The installed RCD type does not "
                "match the required type."
            ),
            page_number=3,
            circuit_name="ODS-1000 Pump",
            actual_value="A",
            expected_value="B",
            recommendation=(
                "Review the VFD manufacturer "
                "RCD requirement."
            ),
        ),
        CheckResult(
            rule_code="MOTOR_OVERLOAD_001",
            severity=CheckSeverity.PASS,
            message=(
                "The VFD electronic motor overload "
                "protection is enabled."
            ),
            page_number=3,
            circuit_name="ODS-1000 Pump",
        ),
    ]

    return (
        motor_results,
        cable_results,
        protection_results,
    )


def main() -> None:
    """Build and print one engineering finding report."""

    (
        motor_results,
        cable_results,
        protection_results,
    ) = create_demo_result_groups()

    report = FindingReport.from_check_result_groups(
        motor_results,
        cable_results,
        protection_results,
    )

    print("ENGINEERING FINDINGS")
    print("=" * 60)
    print()

    for finding in report.findings:
        print_finding(finding)

    print("SUMMARY")
    print("=" * 60)
    print(f"Total: {report.summary.total_count}")
    print(f"PASS: {report.summary.pass_count}")
    print(f"WARNING: {report.summary.warning_count}")
    print(f"ERROR: {report.summary.error_count}")
    print(f"REVIEW: {report.summary.review_count}")
    print(
        "Actionable: "
        f"{report.summary.actionable_count}"
    )
    print()

    print("ACTIONABLE FINDINGS")
    print("=" * 60)

    for finding in report.actionable_findings:
        print(
            f"{finding.severity.value}: "
            f"{finding.rule_code}"
        )


if __name__ == "__main__":
    main()