from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)
from electrical_project_analyzer.review.rcd_checks import (
    check_rcd_nominal_current,
    check_rcd_residual_current_data,
    check_rcd_type,
    review_rcd_protection,
)


@dataclass
class RcdCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    mcb_current_a: float | None = 25.0
    elcb_current_a: float | None = 25.0
    elcb_residual_current_ma: float | None = 30.0


def make_context() -> ProtectionCheckContext:
    return ProtectionCheckContext(
        vfd_input_current_a=12.0,
        installed_rcd_type="Type B",
        required_rcd_type="B",
    )


def test_rcd_nominal_current_returns_pass() -> None:
    result = check_rcd_nominal_current(
        RcdCircuitStub(),
        make_context(),
    )

    assert result.rule_code == "RCD_CURRENT_001"
    assert result.severity is CheckSeverity.PASS


def test_rcd_nominal_current_returns_error() -> None:
    circuit = RcdCircuitStub(
        mcb_current_a=32.0,
        elcb_current_a=25.0,
    )

    result = check_rcd_nominal_current(
        circuit,
        make_context(),
    )

    assert result.severity is CheckSeverity.ERROR
    assert result.expected_value == ">= 32.00 A"


def test_rcd_nominal_current_returns_review_without_reference() -> None:
    circuit = RcdCircuitStub(
        mcb_current_a=None,
    )
    context = ProtectionCheckContext()

    result = check_rcd_nominal_current(
        circuit,
        context,
    )

    assert result.severity is CheckSeverity.REVIEW


def test_rcd_type_returns_pass() -> None:
    result = check_rcd_type(
        RcdCircuitStub(),
        make_context(),
    )

    assert result.rule_code == "RCD_TYPE_001"
    assert result.severity is CheckSeverity.PASS


def test_rcd_type_returns_error_for_mismatch() -> None:
    context = ProtectionCheckContext(
        installed_rcd_type="A",
        required_rcd_type="B",
    )

    result = check_rcd_type(
        RcdCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.ERROR


def test_rcd_type_returns_review_for_missing_type() -> None:
    result = check_rcd_type(
        RcdCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_rcd_residual_current_data_returns_pass() -> None:
    result = check_rcd_residual_current_data(
        RcdCircuitStub(
            elcb_residual_current_ma=30.0,
        )
    )

    assert result.rule_code == "RCD_RESIDUAL_DATA_001"
    assert result.severity is CheckSeverity.PASS


def test_rcd_residual_current_data_returns_review() -> None:
    result = check_rcd_residual_current_data(
        RcdCircuitStub(
            elcb_residual_current_ma=None,
        )
    )

    assert result.severity is CheckSeverity.REVIEW


def test_review_rcd_protection_runs_all_checks() -> None:
    results = review_rcd_protection(
        RcdCircuitStub(),
        make_context(),
    )

    assert [result.rule_code for result in results] == [
        "RCD_CURRENT_001",
        "RCD_TYPE_001",
        "RCD_RESIDUAL_DATA_001",
    ]
