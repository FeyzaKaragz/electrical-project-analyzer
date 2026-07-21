from dataclasses import dataclass

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.maintenance_switch_checks import (
    review_maintenance_switch,
)
from electrical_project_analyzer.review.motor_protection_checks import (
    review_motor_protection,
)
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)
from electrical_project_analyzer.review.rcd_checks import (
    review_rcd_protection,
)
from electrical_project_analyzer.review.vfd_protection_checks import (
    review_vfd_upstream_protection,
)


@dataclass(slots=True)
class DemoProtectionCircuit:
    page_number: int
    circuit_name: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    mcb_current_a: float | None
    mcb_curve: str | None
    elcb_current_a: float | None
    elcb_residual_current_ma: float | None


def print_result(result: CheckResult) -> None:
    """Print one protection engineering result."""

    print(f"[{result.severity.value}] {result.rule_code}")
    print(f"  Message: {result.message}")

    if result.circuit_name is not None:
        print(f"  Circuit: {result.circuit_name}")

    if result.page_number is not None:
        print(f"  Page: {result.page_number}")

    if result.actual_value is not None:
        print(f"  Actual: {result.actual_value}")

    if result.expected_value is not None:
        print(f"  Expected: {result.expected_value}")

    if result.recommendation is not None:
        print(f"  Recommendation: {result.recommendation}")

    print()


def main() -> None:
    """Run Session 18 checks using known sample project values."""

    circuit = DemoProtectionCircuit(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        motor_power_kw=4.0,
        motor_current_a=7.23,
        mcb_current_a=25.0,
        mcb_curve="C",
        elcb_current_a=25.0,
        elcb_residual_current_ma=30.0,
    )

    context = ProtectionCheckContext(
        vfd_input_current_a=12.0,
        vfd_recommended_protection_a=25.0,
        installed_rcd_type="B",
        required_rcd_type="B",
        required_mcb_curve="C",
        maintenance_switch_rated_current_a=25.0,
        maintenance_switch_ac3_power_kw=5.5,
        maintenance_switch_ac23_power_kw=7.5,
        switching_under_load=False,
        vfd_motor_overload_protection_enabled=True,
    )

    all_results: list[CheckResult] = []

    all_results.extend(
        review_vfd_upstream_protection(
            circuit,
            context,
        )
    )
    all_results.extend(
        review_rcd_protection(
            circuit,
            context,
        )
    )
    all_results.extend(
        review_maintenance_switch(
            circuit,
            context,
        )
    )
    all_results.extend(
        review_motor_protection(
            circuit,
            context,
        )
    )

    print("PROTECTION AND VFD COORDINATION CHECKS")
    print("=" * 60)

    for result in all_results:
        print_result(result)

    print("SUMMARY")
    print("=" * 60)

    severity_counts: dict[str, int] = {}

    for result in all_results:
        severity = result.severity.value
        severity_counts[severity] = (
            severity_counts.get(
                severity,
                0,
            )
            + 1
        )

    for severity in (
        "PASS",
        "WARNING",
        "ERROR",
        "REVIEW",
    ):
        print(f"{severity}: {severity_counts.get(severity, 0)}")

    print()
    print("Engineering notes:")
    print("- VFD output current is not used as the VFD input current.")
    print("- Manufacturer protection recommendations must be entered separately.")
    print("- RCD type suitability is based on the configured manufacturer requirement.")
    print(
        "- Motor overload protection does not replace "
        "upstream short-circuit protection."
    )


if __name__ == "__main__":
    main()
from dataclasses import dataclass

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.maintenance_switch_checks import (
    review_maintenance_switch,
)
from electrical_project_analyzer.review.motor_protection_checks import (
    review_motor_protection,
)
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)
from electrical_project_analyzer.review.rcd_checks import (
    review_rcd_protection,
)
from electrical_project_analyzer.review.vfd_protection_checks import (
    review_vfd_upstream_protection,
)


@dataclass(slots=True)
class DemoProtectionCircuit:
    page_number: int
    circuit_name: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    mcb_current_a: float | None
    mcb_curve: str | None
    elcb_current_a: float | None
    elcb_residual_current_ma: float | None


def print_result(result: CheckResult) -> None:
    """Print one protection engineering result."""

    print(f"[{result.severity.value}] {result.rule_code}")
    print(f"  Message: {result.message}")

    if result.circuit_name is not None:
        print(f"  Circuit: {result.circuit_name}")

    if result.page_number is not None:
        print(f"  Page: {result.page_number}")

    if result.actual_value is not None:
        print(f"  Actual: {result.actual_value}")

    if result.expected_value is not None:
        print(f"  Expected: {result.expected_value}")

    if result.recommendation is not None:
        print(f"  Recommendation: {result.recommendation}")

    print()


def main() -> None:
    """Run Session 18 checks using known sample project values."""

    circuit = DemoProtectionCircuit(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        motor_power_kw=4.0,
        motor_current_a=7.23,
        mcb_current_a=25.0,
        mcb_curve="C",
        elcb_current_a=25.0,
        elcb_residual_current_ma=30.0,
    )

    context = ProtectionCheckContext(
        vfd_input_current_a=12.0,
        vfd_recommended_protection_a=25.0,
        installed_rcd_type="B",
        required_rcd_type="B",
        required_mcb_curve="C",
        maintenance_switch_rated_current_a=25.0,
        maintenance_switch_ac3_power_kw=5.5,
        maintenance_switch_ac23_power_kw=7.5,
        switching_under_load=False,
        vfd_motor_overload_protection_enabled=True,
    )

    all_results: list[CheckResult] = []

    all_results.extend(
        review_vfd_upstream_protection(
            circuit,
            context,
        )
    )
    all_results.extend(
        review_rcd_protection(
            circuit,
            context,
        )
    )
    all_results.extend(
        review_maintenance_switch(
            circuit,
            context,
        )
    )
    all_results.extend(
        review_motor_protection(
            circuit,
            context,
        )
    )

    print("PROTECTION AND VFD COORDINATION CHECKS")
    print("=" * 60)

    for result in all_results:
        print_result(result)

    print("SUMMARY")
    print("=" * 60)

    severity_counts: dict[str, int] = {}

    for result in all_results:
        severity = result.severity.value
        severity_counts[severity] = severity_counts.get(
            severity,
            0,
        ) + 1

    for severity in (
        "PASS",
        "WARNING",
        "ERROR",
        "REVIEW",
    ):
        print(
            f"{severity}: "
            f"{severity_counts.get(severity, 0)}"
        )

    print()
    print("Engineering notes:")
    print(
        "- VFD output current is not used as the "
        "VFD input current."
    )
    print(
        "- Manufacturer protection recommendations "
        "must be entered separately."
    )
    print(
        "- RCD type suitability is based on the "
        "configured manufacturer requirement."
    )
    print(
        "- Motor overload protection does not replace "
        "upstream short-circuit protection."
    )


if __name__ == "__main__":
    main()