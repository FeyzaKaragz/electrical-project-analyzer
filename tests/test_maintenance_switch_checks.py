from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.maintenance_switch_checks import (
    check_maintenance_switch_ac3_power,
    check_maintenance_switch_ac23_application,
    check_maintenance_switch_current,
    review_maintenance_switch,
)
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


@dataclass
class MaintenanceSwitchCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    motor_current_a: float | None = 7.23
    motor_power_kw: float | None = 4.0


def make_context() -> ProtectionCheckContext:
    return ProtectionCheckContext(
        maintenance_switch_rated_current_a=25.0,
        maintenance_switch_ac3_power_kw=5.5,
        maintenance_switch_ac23_power_kw=7.5,
        switching_under_load=False,
    )


def test_maintenance_switch_current_returns_pass() -> None:
    result = check_maintenance_switch_current(
        MaintenanceSwitchCircuitStub(),
        make_context(),
    )

    assert result.rule_code == "MAINT_SWITCH_CURRENT_001"
    assert result.severity is CheckSeverity.PASS


def test_maintenance_switch_current_returns_error() -> None:
    context = ProtectionCheckContext(
        maintenance_switch_rated_current_a=5.0,
    )

    result = check_maintenance_switch_current(
        MaintenanceSwitchCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.ERROR


def test_maintenance_switch_current_returns_review() -> None:
    result = check_maintenance_switch_current(
        MaintenanceSwitchCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_maintenance_switch_ac3_returns_pass() -> None:
    result = check_maintenance_switch_ac3_power(
        MaintenanceSwitchCircuitStub(),
        make_context(),
    )

    assert result.rule_code == "MAINT_SWITCH_AC3_001"
    assert result.severity is CheckSeverity.PASS


def test_maintenance_switch_ac3_returns_error() -> None:
    context = ProtectionCheckContext(
        maintenance_switch_ac3_power_kw=3.0,
    )

    result = check_maintenance_switch_ac3_power(
        MaintenanceSwitchCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.ERROR


def test_maintenance_switch_ac3_returns_review() -> None:
    result = check_maintenance_switch_ac3_power(
        MaintenanceSwitchCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_ac23_returns_pass_for_no_load_isolation() -> None:
    context = ProtectionCheckContext(
        switching_under_load=False,
    )

    result = check_maintenance_switch_ac23_application(
        MaintenanceSwitchCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "No-load isolation"


def test_ac23_returns_pass_for_sufficient_rating() -> None:
    context = ProtectionCheckContext(
        switching_under_load=True,
        maintenance_switch_ac23_power_kw=7.5,
    )

    result = check_maintenance_switch_ac23_application(
        MaintenanceSwitchCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.PASS


def test_ac23_returns_error_for_insufficient_rating() -> None:
    context = ProtectionCheckContext(
        switching_under_load=True,
        maintenance_switch_ac23_power_kw=3.0,
    )

    result = check_maintenance_switch_ac23_application(
        MaintenanceSwitchCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.ERROR


def test_ac23_returns_review_when_application_is_unknown() -> None:
    result = check_maintenance_switch_ac23_application(
        MaintenanceSwitchCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_review_maintenance_switch_runs_all_checks() -> None:
    results = review_maintenance_switch(
        MaintenanceSwitchCircuitStub(),
        make_context(),
    )

    assert [result.rule_code for result in results] == [
        "MAINT_SWITCH_CURRENT_001",
        "MAINT_SWITCH_AC3_001",
        "MAINT_SWITCH_AC23_001",
    ]
