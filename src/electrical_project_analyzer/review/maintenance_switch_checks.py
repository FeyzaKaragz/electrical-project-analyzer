from typing import Protocol

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


class MaintenanceSwitchCircuitLike(Protocol):
    """Circuit data required by maintenance switch checks."""

    page_number: int
    circuit_name: str | None
    motor_current_a: float | None
    motor_power_kw: float | None


def check_maintenance_switch_current(
    circuit: MaintenanceSwitchCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Check maintenance-switch nominal current."""

    switch_current_a = context.maintenance_switch_rated_current_a

    if (
        circuit.motor_current_a is None
        or circuit.motor_current_a <= 0
        or switch_current_a is None
    ):
        return CheckResult(
            rule_code="MAINT_SWITCH_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Maintenance-switch current cannot be checked because "
                "motor or switch current data is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=switch_current_a,
            expected_value="Motor and switch nominal currents",
            recommendation=(
                "Complete the motor current and maintenance-switch "
                "nominal-current data."
            ),
        )

    if switch_current_a < circuit.motor_current_a:
        return CheckResult(
            rule_code="MAINT_SWITCH_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=(
                "Maintenance-switch nominal current is lower than the "
                "motor rated current."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{switch_current_a:.2f} A",
            expected_value=f">= {circuit.motor_current_a:.2f} A",
            recommendation=(
                "Select a maintenance switch with a sufficient nominal "
                "current and suitable utilization category."
            ),
        )

    return CheckResult(
        rule_code="MAINT_SWITCH_CURRENT_001",
        severity=CheckSeverity.PASS,
        message=(
            "Maintenance-switch nominal current is not lower than the "
            "motor rated current."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{switch_current_a:.2f} A",
        expected_value=f">= {circuit.motor_current_a:.2f} A",
    )


def check_maintenance_switch_ac3_power(
    circuit: MaintenanceSwitchCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Compare AC-3 power rating with motor power."""

    switch_power_kw = context.maintenance_switch_ac3_power_kw

    if (
        circuit.motor_power_kw is None
        or circuit.motor_power_kw <= 0
        or switch_power_kw is None
    ):
        return CheckResult(
            rule_code="MAINT_SWITCH_AC3_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The maintenance-switch AC-3 power rating cannot be "
                "checked because required data is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=switch_power_kw,
            expected_value="Motor power and AC-3 power rating",
            recommendation=(
                "Add the motor power and the AC-3 power rating at the project voltage."
            ),
        )

    if switch_power_kw < circuit.motor_power_kw:
        return CheckResult(
            rule_code="MAINT_SWITCH_AC3_001",
            severity=CheckSeverity.ERROR,
            message=(
                "The maintenance-switch AC-3 power rating is lower than "
                "the motor power."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{switch_power_kw:.2f} kW",
            expected_value=f">= {circuit.motor_power_kw:.2f} kW",
            recommendation=(
                "Select a switch with a sufficient AC-3 power rating at "
                "the project voltage."
            ),
        )

    return CheckResult(
        rule_code="MAINT_SWITCH_AC3_001",
        severity=CheckSeverity.PASS,
        message=(
            "The maintenance-switch AC-3 power rating is not lower than "
            "the motor power."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{switch_power_kw:.2f} kW",
        expected_value=f">= {circuit.motor_power_kw:.2f} kW",
    )


def check_maintenance_switch_ac23_application(
    circuit: MaintenanceSwitchCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Check AC-23 rating when the switch may operate under load."""

    if context.switching_under_load is None:
        return CheckResult(
            rule_code="MAINT_SWITCH_AC23_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "It is unknown whether the maintenance switch will operate under load."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=None,
            expected_value="switching_under_load value",
            recommendation=(
                "Define whether the switch is only an isolator or is "
                "expected to interrupt the operating load."
            ),
        )

    if context.switching_under_load is False:
        return CheckResult(
            rule_code="MAINT_SWITCH_AC23_001",
            severity=CheckSeverity.PASS,
            message=(
                "The maintenance switch is defined for isolation after "
                "the load has been stopped."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value="No-load isolation",
            expected_value="Switch is not operated under load",
            recommendation=(
                "Ensure the operating procedure and interlocking prevent "
                "normal switching under load."
            ),
        )

    switch_power_kw = context.maintenance_switch_ac23_power_kw

    if (
        circuit.motor_power_kw is None
        or circuit.motor_power_kw <= 0
        or switch_power_kw is None
    ):
        return CheckResult(
            rule_code="MAINT_SWITCH_AC23_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The AC-23 application cannot be checked because motor "
                "or switch power data is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=switch_power_kw,
            expected_value="Motor power and AC-23 power rating",
            recommendation=(
                "Add the AC-23 rating at the project voltage before "
                "allowing switching under load."
            ),
        )

    if switch_power_kw < circuit.motor_power_kw:
        return CheckResult(
            rule_code="MAINT_SWITCH_AC23_001",
            severity=CheckSeverity.ERROR,
            message=(
                "The AC-23 power rating is lower than the motor power "
                "for an under-load switching application."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{switch_power_kw:.2f} kW",
            expected_value=f">= {circuit.motor_power_kw:.2f} kW",
            recommendation=(
                "Use a switch with a sufficient AC-23 rating or prohibit "
                "switching while the load is operating."
            ),
        )

    return CheckResult(
        rule_code="MAINT_SWITCH_AC23_001",
        severity=CheckSeverity.PASS,
        message=(
            "The AC-23 power rating is not lower than the motor power "
            "for the configured under-load application."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{switch_power_kw:.2f} kW",
        expected_value=f">= {circuit.motor_power_kw:.2f} kW",
    )


def review_maintenance_switch(
    circuit: MaintenanceSwitchCircuitLike,
    context: ProtectionCheckContext,
) -> list[CheckResult]:
    """Run maintenance-switch checks."""

    return [
        check_maintenance_switch_current(circuit, context),
        check_maintenance_switch_ac3_power(circuit, context),
        check_maintenance_switch_ac23_application(circuit, context),
    ]
