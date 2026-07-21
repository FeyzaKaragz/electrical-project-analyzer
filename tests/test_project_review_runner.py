from dataclasses import dataclass

from electrical_project_analyzer.application.project_review_runner import (
    ProjectReviewRunner,
)


@dataclass
class ProjectRatingStub:
    project_name: str | None = "Test Panel"
    project_id: str | None = "TEST-001"
    total_power_kw: float | None = 4.0
    rated_current_a: float | None = 8.0
    rated_voltage_v: float | None = 400.0
    control_voltage_v: float | None = 24.0
    frequency_hz: float | None = 50.0
    earthing_type: str | None = "TN-S"
    ip_rating: str | None = "IP54"


@dataclass
class MotorCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"

    motor_tag: str | None = "-3M1"
    motor_power_kw: float | None = 4.0
    motor_current_a: float | None = 7.23
    motor_voltage_v: float | None = 400.0

    motor_cable_tag: str | None = "-3W1"
    motor_cable_cores: int | None = 4
    motor_cable_section_mm2: float | None = 4.0
    motor_cable_type: str | None = "2XSLCH-JB"

    mcb_tag: str | None = "-3F1"
    mcb_current_a: float | None = 25.0
    mcb_curve: str | None = "C"
    mcb_model: str | None = "S203-C25"

    elcb_tag: str | None = "-3F2"
    elcb_current_a: float | None = 25.0
    elcb_residual_current_ma: float | None = 30.0
    elcb_model: str | None = "F204 B-25/0.03"

    vfd_tag: str | None = "-3U1"
    vfd_power_kw: float | None = 5.5
    vfd_current_a: float | None = 13.0
    vfd_model: str | None = "WD770-13A-4"


def test_review_runner_creates_finding_report() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=ProjectRatingStub(),
        motor_circuits=(MotorCircuitStub(),),
    )

    assert report.summary.total_count > 0
    assert len(report.findings) > 0


def test_review_runner_contains_motor_rules() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=ProjectRatingStub(),
        motor_circuits=(MotorCircuitStub(),),
    )

    rule_codes = {finding.rule_code for finding in report.findings}

    assert "MOTOR_DATA_001" in rule_codes
    assert "MOTOR_CURRENT_001" in rule_codes
    assert "VFD_POWER_001" in rule_codes
    assert "VFD_CURRENT_001" in rule_codes


def test_review_runner_contains_cable_rules() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=ProjectRatingStub(),
        motor_circuits=(MotorCircuitStub(),),
    )

    rule_codes = {finding.rule_code for finding in report.findings}

    assert "CABLE_MOTOR_CURRENT_001" in rule_codes
    assert "CABLE_MCB_001" in rule_codes
    assert "CABLE_TYPE_DATA_001" in rule_codes
    assert "CABLE_VOLTAGE_DROP_001" in rule_codes


def test_review_runner_contains_protection_rules() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=ProjectRatingStub(),
        motor_circuits=(MotorCircuitStub(),),
    )

    rule_codes = {finding.rule_code for finding in report.findings}

    assert "VFD_INPUT_MCB_001" in rule_codes
    assert "VFD_RECOMMENDED_MCB_001" in rule_codes
    assert "VFD_MCB_CURVE_001" in rule_codes
    assert "RCD_CURRENT_001" in rule_codes
    assert "RCD_TYPE_001" in rule_codes
    assert "RCD_RESIDUAL_DATA_001" in rule_codes
    assert "MAINT_SWITCH_CURRENT_001" in rule_codes
    assert "MAINT_SWITCH_AC3_001" in rule_codes
    assert "MAINT_SWITCH_AC23_001" in rule_codes
    assert "MOTOR_OVERLOAD_001" in rule_codes


def test_review_runner_contains_project_rules() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=ProjectRatingStub(),
        motor_circuits=(MotorCircuitStub(),),
    )

    rule_codes = {finding.rule_code for finding in report.findings}

    assert "PROJECT_POWER_001" in rule_codes
    assert "PROJECT_CURRENT_001" in rule_codes


def test_review_runner_uses_review_for_missing_context() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=ProjectRatingStub(),
        motor_circuits=(MotorCircuitStub(),),
    )

    assert report.summary.review_count > 0


def test_review_runner_accepts_empty_project() -> None:
    runner = ProjectReviewRunner()

    report = runner.create_report(
        project_rating=None,
        motor_circuits=(),
    )

    assert report.summary.total_count == 0
    assert report.findings == ()
