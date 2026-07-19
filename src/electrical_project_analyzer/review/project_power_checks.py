from collections.abc import Iterable
from math import sqrt
from typing import Protocol

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity

DEFAULT_PROJECT_POWER_FACTOR = 0.85
PROJECT_CURRENT_WARNING_TOLERANCE_PERCENT = 15.0
PROJECT_CURRENT_ERROR_TOLERANCE_PERCENT = 30.0


class ProjectRatingLike(Protocol):
    """Project rating fields required by project power checks."""

    project_name: str | None
    total_power_kw: float | None
    rated_current_a: float | None
    rated_voltage_v: float | None


class MotorPowerLike(Protocol):
    """Motor circuit field required by total power checks."""

    motor_power_kw: float | None


def check_total_motor_power(
    project_rating: ProjectRatingLike,
    motor_circuits: Iterable[MotorPowerLike],
) -> CheckResult:
    """Compare total extracted motor power with project total power."""

    circuits = list(motor_circuits)

    if project_rating.total_power_kw is None:
        return CheckResult(
            rule_code="PROJECT_POWER_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Total motor power cannot be compared because the project "
                "total power is missing."
            ),
            circuit_name=project_rating.project_name,
            actual_value=None,
            expected_value="Project total power",
            recommendation=(
                "Review the cover page and complete the project total power."
            ),
        )

    if project_rating.total_power_kw <= 0:
        return CheckResult(
            rule_code="PROJECT_POWER_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Total motor power cannot be compared because the project "
                "total power is not positive."
            ),
            circuit_name=project_rating.project_name,
            actual_value=project_rating.total_power_kw,
            expected_value="Positive project total power",
            recommendation="Review the project rating extraction result.",
        )

    if not circuits:
        return CheckResult(
            rule_code="PROJECT_POWER_001",
            severity=CheckSeverity.REVIEW,
            message="No motor circuits are available for power comparison.",
            circuit_name=project_rating.project_name,
            actual_value=0,
            expected_value="At least one extracted motor circuit",
            recommendation="Review the motor circuit extraction result.",
        )

    missing_count = sum(circuit.motor_power_kw is None for circuit in circuits)
    invalid_count = sum(
        circuit.motor_power_kw is not None and circuit.motor_power_kw <= 0
        for circuit in circuits
    )

    valid_powers = [
        circuit.motor_power_kw
        for circuit in circuits
        if circuit.motor_power_kw is not None and circuit.motor_power_kw > 0
    ]
    known_motor_power_kw = sum(valid_powers)

    if missing_count > 0 or invalid_count > 0:
        return CheckResult(
            rule_code="PROJECT_POWER_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Total motor power comparison is incomplete because one "
                "or more motor powers are missing or invalid."
            ),
            circuit_name=project_rating.project_name,
            actual_value=f"Known motor power: {known_motor_power_kw:.2f} kW",
            expected_value=(
                f"Project total power: {project_rating.total_power_kw:.2f} kW"
            ),
            recommendation=(
                "Complete all motor power values before evaluating the "
                "project total power."
            ),
        )

    if known_motor_power_kw > project_rating.total_power_kw:
        return CheckResult(
            rule_code="PROJECT_POWER_001",
            severity=CheckSeverity.WARNING,
            message=(
                "The total extracted motor power exceeds the project total "
                "power shown on the cover page."
            ),
            circuit_name=project_rating.project_name,
            actual_value=f"{known_motor_power_kw:.2f} kW",
            expected_value=(f"<= {project_rating.total_power_kw:.2f} kW"),
            recommendation=(
                "Check whether all motors operate simultaneously, whether "
                "alternative motor selections are included, and whether "
                "the cover page total power is correct."
            ),
        )

    return CheckResult(
        rule_code="PROJECT_POWER_001",
        severity=CheckSeverity.PASS,
        message=(
            "The total extracted motor power does not exceed the project total power."
        ),
        circuit_name=project_rating.project_name,
        actual_value=f"{known_motor_power_kw:.2f} kW",
        expected_value=f"<= {project_rating.total_power_kw:.2f} kW",
    )


def check_project_rated_current_consistency(
    project_rating: ProjectRatingLike,
    power_factor: float = DEFAULT_PROJECT_POWER_FACTOR,
    warning_tolerance_percent: float = (PROJECT_CURRENT_WARNING_TOLERANCE_PERCENT),
    error_tolerance_percent: float = (PROJECT_CURRENT_ERROR_TOLERANCE_PERCENT),
) -> CheckResult:
    """Compare project rated current with an approximate current."""

    if (
        project_rating.total_power_kw is None
        or project_rating.rated_current_a is None
        or project_rating.rated_voltage_v is None
    ):
        return CheckResult(
            rule_code="PROJECT_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Project rated current cannot be checked because project "
                "power, voltage, or rated current is missing."
            ),
            circuit_name=project_rating.project_name,
            actual_value=project_rating.rated_current_a,
            expected_value=("Project total power, voltage, and rated current"),
            recommendation=(
                "Review the project rating values extracted from the cover page."
            ),
        )

    if (
        project_rating.total_power_kw <= 0
        or project_rating.rated_current_a <= 0
        or project_rating.rated_voltage_v <= 0
    ):
        return CheckResult(
            rule_code="PROJECT_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "Project rated current cannot be checked because one or "
                "more rating values are not positive."
            ),
            circuit_name=project_rating.project_name,
            actual_value=(
                f"P={project_rating.total_power_kw} kW, "
                f"I={project_rating.rated_current_a} A, "
                f"V={project_rating.rated_voltage_v} V"
            ),
            expected_value="Positive project rating values",
            recommendation="Review the cover page rating values.",
        )

    if not 0 < power_factor <= 1:
        raise ValueError(
            "Project power factor must be greater than zero and at most one."
        )

    if (
        warning_tolerance_percent <= 0
        or error_tolerance_percent < warning_tolerance_percent
    ):
        raise ValueError("Project current tolerance percentages are not valid.")

    approximate_current_a = (
        project_rating.total_power_kw
        * 1000
        / (sqrt(3) * project_rating.rated_voltage_v * power_factor)
    )

    difference_percent = (
        abs(project_rating.rated_current_a - approximate_current_a)
        / approximate_current_a
        * 100
    )

    expected_text = f"{approximate_current_a:.2f} A using cos(phi)={power_factor:.2f}"

    if difference_percent > error_tolerance_percent:
        return CheckResult(
            rule_code="PROJECT_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=(
                "Project rated current differs significantly from the "
                "approximate calculated current."
            ),
            circuit_name=project_rating.project_name,
            actual_value=f"{project_rating.rated_current_a:.2f} A",
            expected_value=expected_text,
            recommendation=(
                "Review total power, rated voltage, rated current, power "
                "factor, simultaneous loads, VFD losses, and auxiliary "
                "loads."
            ),
        )

    if difference_percent > warning_tolerance_percent:
        return CheckResult(
            rule_code="PROJECT_CURRENT_001",
            severity=CheckSeverity.WARNING,
            message=(
                "Project rated current differs from the approximate calculated current."
            ),
            circuit_name=project_rating.project_name,
            actual_value=f"{project_rating.rated_current_a:.2f} A",
            expected_value=expected_text,
            recommendation=(
                "Review simultaneous loads, VFD efficiency, auxiliary "
                "loads, and the actual project power factor."
            ),
        )

    return CheckResult(
        rule_code="PROJECT_CURRENT_001",
        severity=CheckSeverity.PASS,
        message=(
            "Project rated current is consistent with the approximate "
            "calculated current."
        ),
        circuit_name=project_rating.project_name,
        actual_value=f"{project_rating.rated_current_a:.2f} A",
        expected_value=expected_text,
    )


def review_project_power(
    project_rating: ProjectRatingLike,
    motor_circuits: Iterable[MotorPowerLike],
) -> list[CheckResult]:
    """Run the Session 16 project power checks."""

    circuits = list(motor_circuits)

    return [
        check_total_motor_power(project_rating, circuits),
        check_project_rated_current_consistency(project_rating),
    ]
