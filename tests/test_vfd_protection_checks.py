from dataclasses import dataclass

from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)
from electrical_project_analyzer.review.vfd_protection_checks import (
    check_mcb_against_vfd_input_current,
    check_mcb_against_vfd_recommendation,
    check_mcb_curve,
    review_vfd_upstream_protection,
)


@dataclass
class VfdProtectionCircuitStub:
    page_number: int = 3
    circuit_name: str | None = "ODS-1000 Pump"
    mcb_current_a: float | None = 25.0
    mcb_curve: str | None = "C"


def make_context() -> ProtectionCheckContext:
    return ProtectionCheckContext(
        vfd_input_current_a=12.0,
        vfd_recommended_protection_a=25.0,
        required_mcb_curve="C",
    )


def test_mcb_against_vfd_input_current_returns_pass() -> None:
    result = check_mcb_against_vfd_input_current(
        VfdProtectionCircuitStub(),
        make_context(),
    )

    assert result.rule_code == "VFD_INPUT_MCB_001"
    assert result.severity is CheckSeverity.PASS


def test_mcb_against_vfd_input_current_returns_error() -> None:
    circuit = VfdProtectionCircuitStub(
        mcb_current_a=10.0,
    )

    result = check_mcb_against_vfd_input_current(
        circuit,
        make_context(),
    )

    assert result.severity is CheckSeverity.ERROR


def test_mcb_against_vfd_input_current_returns_review() -> None:
    context = ProtectionCheckContext(
        vfd_input_current_a=None,
    )

    result = check_mcb_against_vfd_input_current(
        VfdProtectionCircuitStub(),
        context,
    )

    assert result.severity is CheckSeverity.REVIEW


def test_mcb_recommendation_returns_pass() -> None:
    result = check_mcb_against_vfd_recommendation(
        VfdProtectionCircuitStub(
            mcb_current_a=25.0,
        ),
        make_context(),
    )

    assert result.severity is CheckSeverity.PASS


def test_mcb_recommendation_returns_warning_for_smaller_mcb() -> None:
    result = check_mcb_against_vfd_recommendation(
        VfdProtectionCircuitStub(
            mcb_current_a=20.0,
        ),
        make_context(),
    )

    assert result.severity is CheckSeverity.WARNING


def test_mcb_recommendation_returns_error_for_larger_mcb() -> None:
    result = check_mcb_against_vfd_recommendation(
        VfdProtectionCircuitStub(
            mcb_current_a=32.0,
        ),
        make_context(),
    )

    assert result.severity is CheckSeverity.ERROR


def test_mcb_recommendation_returns_review_when_missing() -> None:
    result = check_mcb_against_vfd_recommendation(
        VfdProtectionCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_mcb_curve_returns_pass() -> None:
    result = check_mcb_curve(
        VfdProtectionCircuitStub(
            mcb_curve="C curve",
        ),
        make_context(),
    )

    assert result.rule_code == "VFD_MCB_CURVE_001"
    assert result.severity is CheckSeverity.PASS


def test_mcb_curve_returns_error_for_mismatch() -> None:
    result = check_mcb_curve(
        VfdProtectionCircuitStub(
            mcb_curve="B",
        ),
        make_context(),
    )

    assert result.severity is CheckSeverity.ERROR


def test_mcb_curve_returns_review_when_requirement_is_missing() -> None:
    result = check_mcb_curve(
        VfdProtectionCircuitStub(),
        ProtectionCheckContext(),
    )

    assert result.severity is CheckSeverity.REVIEW


def test_review_vfd_upstream_protection_runs_all_checks() -> None:
    results = review_vfd_upstream_protection(
        VfdProtectionCircuitStub(),
        make_context(),
    )

    assert [result.rule_code for result in results] == [
        "VFD_INPUT_MCB_001",
        "VFD_RECOMMENDED_MCB_001",
        "VFD_MCB_CURVE_001",
    ]
