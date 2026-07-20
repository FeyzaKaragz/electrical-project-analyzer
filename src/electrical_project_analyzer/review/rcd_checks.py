from typing import Protocol

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


class RcdCircuitLike(Protocol):
    """Circuit data required by RCD checks."""

    page_number: int
    circuit_name: str | None
    mcb_current_a: float | None
    elcb_current_a: float | None
    elcb_residual_current_ma: float | None


def _normalize_rcd_type(value: str) -> str:
    normalized = value.strip().casefold()
    normalized = normalized.replace("type", "")
    normalized = normalized.replace("-", "")
    normalized = normalized.replace(" ", "")
    return normalized


def check_rcd_nominal_current(
    circuit: RcdCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Check whether the RCD nominal current is sufficient."""

    if circuit.elcb_current_a is None or circuit.elcb_current_a <= 0:
        return CheckResult(
            rule_code="RCD_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message="RCD nominal current is missing or invalid.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.elcb_current_a,
            expected_value="Positive RCD nominal current",
            recommendation="Review the extracted ELCB or RCD data.",
        )

    reference_currents: list[float] = []

    if circuit.mcb_current_a is not None and circuit.mcb_current_a > 0:
        reference_currents.append(circuit.mcb_current_a)

    if context.vfd_input_current_a is not None:
        reference_currents.append(context.vfd_input_current_a)

    if not reference_currents:
        return CheckResult(
            rule_code="RCD_CURRENT_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "RCD nominal current cannot be evaluated because no "
                "reference circuit current is available."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.elcb_current_a:.2f} A",
            expected_value="MCB current or VFD input current",
            recommendation=("Complete the MCB or VFD input-current information."),
        )

    required_current_a = max(reference_currents)

    if circuit.elcb_current_a < required_current_a:
        return CheckResult(
            rule_code="RCD_CURRENT_001",
            severity=CheckSeverity.ERROR,
            message=(
                "RCD nominal current is lower than the highest known circuit current."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.elcb_current_a:.2f} A",
            expected_value=f">= {required_current_a:.2f} A",
            recommendation=(
                "Increase the RCD nominal current or review the complete "
                "protection coordination."
            ),
        )

    return CheckResult(
        rule_code="RCD_CURRENT_001",
        severity=CheckSeverity.PASS,
        message=(
            "RCD nominal current is not lower than the highest known circuit current."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{circuit.elcb_current_a:.2f} A",
        expected_value=f">= {required_current_a:.2f} A",
    )


def check_rcd_type(
    circuit: RcdCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Compare installed and required RCD types."""

    if not context.can_check_rcd_type():
        return CheckResult(
            rule_code="RCD_TYPE_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "RCD type cannot be checked because the installed or "
                "required type is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=context.installed_rcd_type,
            expected_value=context.required_rcd_type,
            recommendation=(
                "Add both the installed RCD type and the type required "
                "by the VFD manufacturer or project specification."
            ),
        )

    assert context.installed_rcd_type is not None
    assert context.required_rcd_type is not None

    installed_type = _normalize_rcd_type(context.installed_rcd_type)
    required_type = _normalize_rcd_type(context.required_rcd_type)

    if installed_type != required_type:
        return CheckResult(
            rule_code="RCD_TYPE_001",
            severity=CheckSeverity.ERROR,
            message="The installed RCD type does not match the required type.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=context.installed_rcd_type,
            expected_value=context.required_rcd_type,
            recommendation=(
                "Review the VFD manufacturer instructions and replace "
                "the RCD with the required type where necessary."
            ),
        )

    return CheckResult(
        rule_code="RCD_TYPE_001",
        severity=CheckSeverity.PASS,
        message="The installed RCD type matches the required type.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=context.installed_rcd_type,
        expected_value=context.required_rcd_type,
    )


def check_rcd_residual_current_data(
    circuit: RcdCircuitLike,
) -> CheckResult:
    """Check whether RCD residual-current sensitivity is available."""

    residual_current_ma = circuit.elcb_residual_current_ma

    if residual_current_ma is None or residual_current_ma <= 0:
        return CheckResult(
            rule_code="RCD_RESIDUAL_DATA_001",
            severity=CheckSeverity.REVIEW,
            message=("RCD residual-current sensitivity is missing or invalid."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=residual_current_ma,
            expected_value="Positive residual-current value in mA",
            recommendation=("Extract or enter the RCD residual-current sensitivity."),
        )

    return CheckResult(
        rule_code="RCD_RESIDUAL_DATA_001",
        severity=CheckSeverity.PASS,
        message="RCD residual-current sensitivity data is available.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{residual_current_ma:g} mA",
        expected_value="Positive residual-current value",
        recommendation=(
            "This rule confirms data availability only. Suitability and "
            "selectivity require a separate project-level evaluation."
        ),
    )


def review_rcd_protection(
    circuit: RcdCircuitLike,
    context: ProtectionCheckContext,
) -> list[CheckResult]:
    """Run RCD and ELCB checks."""

    return [
        check_rcd_nominal_current(circuit, context),
        check_rcd_type(circuit, context),
        check_rcd_residual_current_data(circuit),
    ]
