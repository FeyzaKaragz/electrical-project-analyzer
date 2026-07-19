from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.project_power_checks import (
    check_project_rated_current_consistency,
    check_total_motor_power,
    review_project_power,
)


@dataclass
class ProjectRatingStub:
    project_name: str | None = "ODS & HEX PUMP CONTROL PANEL"
    total_power_kw: float | None = 12.5
    rated_current_a: float | None = 22.0
    rated_voltage_v: float | None = 400.0


@dataclass
class MotorPowerStub:
    motor_power_kw: float | None


def test_total_motor_power_returns_pass() -> None:
    project = ProjectRatingStub()
    circuits = [
        MotorPowerStub(4.0),
        MotorPowerStub(7.5),
        MotorPowerStub(0.65),
    ]

    result = check_total_motor_power(project, circuits)

    assert result.rule_code == "PROJECT_POWER_001"
    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "12.15 kW"


def test_total_motor_power_returns_warning_when_total_is_exceeded() -> None:
    project = ProjectRatingStub(total_power_kw=12.5)
    circuits = [
        MotorPowerStub(10.0),
        MotorPowerStub(5.0),
    ]

    result = check_total_motor_power(project, circuits)

    assert result.severity is CheckSeverity.WARNING
    assert result.actual_value == "15.00 kW"
    assert result.recommendation is not None


def test_total_motor_power_returns_review_for_missing_motor_power() -> None:
    project = ProjectRatingStub()
    circuits = [
        MotorPowerStub(4.0),
        MotorPowerStub(None),
    ]

    result = check_total_motor_power(project, circuits)

    assert result.severity is CheckSeverity.REVIEW
    assert result.recommendation is not None


def test_total_motor_power_returns_review_without_circuits() -> None:
    project = ProjectRatingStub()

    result = check_total_motor_power(project, [])

    assert result.severity is CheckSeverity.REVIEW


def test_project_rated_current_returns_pass() -> None:
    project = ProjectRatingStub(
        total_power_kw=12.5,
        rated_current_a=22.0,
        rated_voltage_v=400.0,
    )

    result = check_project_rated_current_consistency(project)

    assert result.rule_code == "PROJECT_CURRENT_001"
    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "22.00 A"


def test_project_rated_current_returns_warning() -> None:
    project = ProjectRatingStub(
        total_power_kw=12.5,
        rated_current_a=26.0,
        rated_voltage_v=400.0,
    )

    result = check_project_rated_current_consistency(project)

    assert result.severity is CheckSeverity.WARNING
    assert result.recommendation is not None


def test_project_rated_current_returns_error() -> None:
    project = ProjectRatingStub(
        total_power_kw=12.5,
        rated_current_a=30.0,
        rated_voltage_v=400.0,
    )

    result = check_project_rated_current_consistency(project)

    assert result.severity is CheckSeverity.ERROR
    assert result.recommendation is not None


def test_project_rated_current_returns_review_for_missing_data() -> None:
    project = ProjectRatingStub(
        rated_voltage_v=None,
    )

    result = check_project_rated_current_consistency(project)

    assert result.severity is CheckSeverity.REVIEW


def test_review_project_power_runs_all_checks() -> None:
    project = ProjectRatingStub()
    circuits = [
        MotorPowerStub(4.0),
        MotorPowerStub(7.5),
        MotorPowerStub(0.65),
    ]

    results = review_project_power(project, circuits)

    assert [result.rule_code for result in results] == [
        "PROJECT_POWER_001",
        "PROJECT_CURRENT_001",
    ]
