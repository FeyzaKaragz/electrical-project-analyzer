from typing import Protocol

from electrical_project_analyzer.calculations.motor_current import (
    DEFAULT_MOTOR_EFFICIENCY,
    DEFAULT_MOTOR_POWER_FACTOR,
    calculate_three_phase_motor_current,
)
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity

CURRENT_WARNING_TOLERANCE_PERCENT = 15.0
CURRENT_ERROR_TOLERANCE_PERCENT = 30.0

EXPECTED_MOTOR_DATA_DESCRIPTION = (
    "Motor tag, motor power, motor rated current, and motor voltage"
)


class MotorCircuitLike(Protocol):
    """Minimum motor circuit data required by engineering checks."""

    page_number: int
    circuit_name: str | None
    motor_tag: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None
    vfd_power_kw: float | None
    vfd_current_a: float | None


def check_required_motor_data(
    circuit: MotorCircuitLike,
) -> CheckResult:
    """Check whether the basic motor data is available."""

    missing_fields: list[str] = []

    if circuit.motor_tag is None or not circuit.motor_tag.strip():
        missing_fields.append("motor_tag")

    if circuit.motor_power_kw is None:
        missing_fields.append("motor_power_kw")

    if circuit.motor_current_a is None:
        missing_fields.append("motor_current_a")

    if circuit.motor_voltage_v is None:
        missing_fields.append("motor_voltage_v")

    if missing_fields:
        missing_text = ", ".join(missing_fields)

        return CheckResult(
            rule_code="MOTOR_DATA_001",
            severity=CheckSeverity.REVIEW,
            message=f"Required motor data is missing: {missing_text}.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=missing_text,
            expected_value=EXPECTED_MOTOR_DATA_DESCRIPTION,
            recommendation=(
                "Review the PDF extraction result and complete the missing motor data."
            ),
        )

    return CheckResult(
        rule_code="MOTOR_DATA_001",
        severity=CheckSeverity.PASS,
        message="Required motor data is available.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value="Complete",
        expected_value=EXPECTED_MOTOR_DATA_DESCRIPTION,
    )


def check_motor_current_consistency(
    circuit: MotorCircuitLike,
    power_factor: float = DEFAULT_MOTOR_POWER_FACTOR,
    efficiency: float = DEFAULT_MOTOR_EFFICIENCY,
    warning_tolerance_percent: float = (CURRENT_WARNING_TOLERANCE_PERCENT),
    error_tolerance_percent: float = CURRENT_ERROR_TOLERANCE_PERCENT,
) -> CheckResult:
    """Compare motor rated current with an approximate calculated current."""

    if (
        circuit.motor_power_kw is None
        or circuit.motor_current_a is None
        or circuit.motor_voltage_v is None
    ):
        return CheckResult(
            rule_code="MOTOR_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Motor current consistency cannot be checked because "
                "required data is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.motor_current_a,
            expected_value=("Motor power, rated current, and voltage are required"),
            recommendation=(
                "Complete the missing motor data before checking current consistency."
            ),
        )

    if (
        circuit.motor_power_kw <= 0
        or circuit.motor_current_a <= 0
        or circuit.motor_voltage_v <= 0
    ):
        return CheckResult(
            rule_code="MOTOR_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Motor current consistency cannot be checked because one "
                "or more values are not positive."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=(
                f"P={circuit.motor_power_kw} kW, "
                f"I={circuit.motor_current_a} A, "
                f"V={circuit.motor_voltage_v} V"
            ),
            expected_value="Positive motor power, current, and voltage",
            recommendation="Review the extracted motor data.",
        )

    if (
        warning_tolerance_percent <= 0
        or error_tolerance_percent < warning_tolerance_percent
    ):
        raise ValueError("Current tolerance percentages are not valid.")

    calculated_current_a = calculate_three_phase_motor_current(
        power_kw=circuit.motor_power_kw,
        voltage_v=circuit.motor_voltage_v,
        power_factor=power_factor,
        efficiency=efficiency,
    )

    difference_percent = (
        abs(circuit.motor_current_a - calculated_current_a) / calculated_current_a * 100
    )

    assumption_text = (
        f"Calculated current: {calculated_current_a:.2f} A using "
        f"cos(phi)={power_factor:.2f} and efficiency={efficiency:.2f}"
    )

    if difference_percent > error_tolerance_percent:
        return CheckResult(
            rule_code="MOTOR_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=(
                "Motor rated current differs significantly from the "
                "approximate calculated current."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.motor_current_a:.2f} A",
            expected_value=assumption_text,
            recommendation=(
                "Verify the motor power, voltage, rated current, power "
                "factor, and efficiency."
            ),
        )

    if difference_percent > warning_tolerance_percent:
        return CheckResult(
            rule_code="MOTOR_CURRENT_001",
            severity=CheckSeverity.WARNING,
            message=(
                "Motor rated current differs from the approximate calculated current."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.motor_current_a:.2f} A",
            expected_value=assumption_text,
            recommendation=(
                "Check the motor nameplate and manufacturer data. The "
                "calculation uses assumed power factor and efficiency."
            ),
        )

    return CheckResult(
        rule_code="MOTOR_CURRENT_001",
        severity=CheckSeverity.PASS,
        message=(
            "Motor rated current is consistent with the approximate calculated current."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{circuit.motor_current_a:.2f} A",
        expected_value=assumption_text,
    )


def check_vfd_power(
    circuit: MotorCircuitLike,
) -> CheckResult:
    """Check whether the VFD power is at least the motor power."""

    if circuit.motor_power_kw is None or circuit.vfd_power_kw is None:
        return CheckResult(
            rule_code="VFD_POWER_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "VFD power cannot be checked because motor or VFD power is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.vfd_power_kw,
            expected_value="VFD power greater than or equal to motor power",
            recommendation=(
                "Review the PDF and complete the motor and VFD power data."
            ),
        )

    if circuit.motor_power_kw <= 0 or circuit.vfd_power_kw <= 0:
        return CheckResult(
            rule_code="VFD_POWER_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "VFD power cannot be checked because motor or VFD power "
                "is not positive."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.vfd_power_kw} kW",
            expected_value=f">= {circuit.motor_power_kw} kW",
            recommendation="Review the extracted motor and VFD power data.",
        )

    if circuit.vfd_power_kw < circuit.motor_power_kw:
        return CheckResult(
            rule_code="VFD_POWER_001",
            severity=CheckSeverity.ERROR,
            message="VFD power is lower than motor power.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.vfd_power_kw:.2f} kW",
            expected_value=f">= {circuit.motor_power_kw:.2f} kW",
            recommendation=(
                "Verify the VFD selection using motor current, duty type, "
                "overload requirement, and manufacturer data."
            ),
        )

    return CheckResult(
        rule_code="VFD_POWER_001",
        severity=CheckSeverity.PASS,
        message="VFD power is not lower than motor power.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{circuit.vfd_power_kw:.2f} kW",
        expected_value=f">= {circuit.motor_power_kw:.2f} kW",
    )


def check_vfd_current(
    circuit: MotorCircuitLike,
) -> CheckResult:
    """Check whether VFD rated current is at least motor rated current."""

    if circuit.motor_current_a is None or circuit.vfd_current_a is None:
        return CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "VFD current cannot be checked because motor or VFD current is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.vfd_current_a,
            expected_value=("VFD rated current greater than or equal to motor current"),
            recommendation=(
                "Review the PDF and complete the motor and VFD current data."
            ),
        )

    if circuit.motor_current_a <= 0 or circuit.vfd_current_a <= 0:
        return CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "VFD current cannot be checked because motor or VFD "
                "current is not positive."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.vfd_current_a} A",
            expected_value=f">= {circuit.motor_current_a} A",
            recommendation="Review the extracted motor and VFD current data.",
        )

    if circuit.vfd_current_a < circuit.motor_current_a:
        return CheckResult(
            rule_code="VFD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message="VFD rated current is lower than motor rated current.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.vfd_current_a:.2f} A",
            expected_value=f">= {circuit.motor_current_a:.2f} A",
            recommendation=(
                "Select the VFD according to motor rated current, overload "
                "requirement, duty type, and manufacturer instructions."
            ),
        )

    return CheckResult(
        rule_code="VFD_CURRENT_001",
        severity=CheckSeverity.PASS,
        message="VFD rated current is not lower than motor rated current.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{circuit.vfd_current_a:.2f} A",
        expected_value=f">= {circuit.motor_current_a:.2f} A",
    )


def review_motor_circuit(
    circuit: MotorCircuitLike,
) -> list[CheckResult]:
    """Run the Session 16 checks for one motor circuit."""

    return [
        check_required_motor_data(circuit),
        check_motor_current_consistency(circuit),
        check_vfd_power(circuit),
        check_vfd_current(circuit),
    ]
