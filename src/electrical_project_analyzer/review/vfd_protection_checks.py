from typing import Protocol

from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity
from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


class VfdProtectionCircuitLike(Protocol):
    """Circuit data required by VFD upstream protection checks."""

    page_number: int
    circuit_name: str | None
    mcb_current_a: float | None
    mcb_curve: str | None


def _normalize_curve(value: str) -> str:
    normalized = value.strip().casefold()
    normalized = normalized.replace("curve", "")
    return normalized.strip()


def check_mcb_against_vfd_input_current(
    circuit: VfdProtectionCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Check whether MCB current is below the VFD input current."""

    if circuit.mcb_current_a is None or circuit.mcb_current_a <= 0:
        return CheckResult(
            rule_code="VFD_INPUT_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "VFD input protection cannot be checked because the "
                "installed MCB current is missing or invalid."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.mcb_current_a,
            expected_value="Positive installed MCB current",
            recommendation="Review the extracted MCB data.",
        )

    if context.vfd_input_current_a is None:
        return CheckResult(
            rule_code="VFD_INPUT_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "VFD input protection cannot be checked because the "
                "VFD input current is unavailable."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.mcb_current_a:.2f} A",
            expected_value="Manufacturer VFD input current",
            recommendation=("Add the VFD input current from the manufacturer data."),
        )

    if circuit.mcb_current_a < context.vfd_input_current_a:
        return CheckResult(
            rule_code="VFD_INPUT_MCB_001",
            severity=CheckSeverity.ERROR,
            message="MCB current is lower than the VFD input current.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.mcb_current_a:.2f} A",
            expected_value=f">= {context.vfd_input_current_a:.2f} A",
            recommendation=(
                "Review the upstream MCB selection using the VFD manufacturer data."
            ),
        )

    return CheckResult(
        rule_code="VFD_INPUT_MCB_001",
        severity=CheckSeverity.PASS,
        message="MCB current is not lower than the VFD input current.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{circuit.mcb_current_a:.2f} A",
        expected_value=f">= {context.vfd_input_current_a:.2f} A",
    )


def check_mcb_against_vfd_recommendation(
    circuit: VfdProtectionCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Compare installed MCB current with the VFD recommendation."""

    if circuit.mcb_current_a is None or circuit.mcb_current_a <= 0:
        return CheckResult(
            rule_code="VFD_RECOMMENDED_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The installed MCB cannot be compared with the VFD "
                "recommendation because its current is missing."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.mcb_current_a,
            expected_value="Positive installed MCB current",
            recommendation="Review the extracted MCB data.",
        )

    recommended_current_a = context.vfd_recommended_protection_a

    if recommended_current_a is None:
        return CheckResult(
            rule_code="VFD_RECOMMENDED_MCB_001",
            severity=CheckSeverity.REVIEW,
            message=("The VFD manufacturer protection recommendation is unavailable."),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.mcb_current_a:.2f} A",
            expected_value="Manufacturer protection recommendation",
            recommendation=(
                "Add the recommended MCB or fuse value from the VFD "
                "manufacturer documentation."
            ),
        )

    if circuit.mcb_current_a > recommended_current_a:
        return CheckResult(
            rule_code="VFD_RECOMMENDED_MCB_001",
            severity=CheckSeverity.ERROR,
            message=(
                "The installed MCB current exceeds the VFD manufacturer "
                "protection recommendation."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.mcb_current_a:.2f} A",
            expected_value=f"<= {recommended_current_a:.2f} A",
            recommendation=(
                "Use the manufacturer-approved upstream protection device and rating."
            ),
        )

    if circuit.mcb_current_a < recommended_current_a:
        return CheckResult(
            rule_code="VFD_RECOMMENDED_MCB_001",
            severity=CheckSeverity.WARNING,
            message=(
                "The installed MCB current is lower than the VFD "
                "manufacturer recommendation."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=f"{circuit.mcb_current_a:.2f} A",
            expected_value=f"{recommended_current_a:.2f} A",
            recommendation=(
                "Check whether the smaller MCB may cause nuisance "
                "tripping during VFD charging or operation."
            ),
        )

    return CheckResult(
        rule_code="VFD_RECOMMENDED_MCB_001",
        severity=CheckSeverity.PASS,
        message=(
            "The installed MCB current matches the VFD manufacturer recommendation."
        ),
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=f"{circuit.mcb_current_a:.2f} A",
        expected_value=f"{recommended_current_a:.2f} A",
    )


def check_mcb_curve(
    circuit: VfdProtectionCircuitLike,
    context: ProtectionCheckContext,
) -> CheckResult:
    """Compare the installed MCB curve with the required curve."""

    if circuit.mcb_curve is None or not circuit.mcb_curve.strip():
        return CheckResult(
            rule_code="VFD_MCB_CURVE_001",
            severity=CheckSeverity.REVIEW,
            message="The installed MCB curve is missing.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.mcb_curve,
            expected_value=context.required_mcb_curve,
            recommendation="Review the MCB curve extracted from the PDF.",
        )

    if context.required_mcb_curve is None:
        return CheckResult(
            rule_code="VFD_MCB_CURVE_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The required MCB curve is not available in the "
                "manufacturer or project data."
            ),
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.mcb_curve,
            expected_value="Required MCB curve",
            recommendation=(
                "Add the required MCB curve from the VFD manufacturer "
                "documentation or project specification."
            ),
        )

    installed_curve = _normalize_curve(circuit.mcb_curve)
    required_curve = _normalize_curve(context.required_mcb_curve)

    if installed_curve != required_curve:
        return CheckResult(
            rule_code="VFD_MCB_CURVE_001",
            severity=CheckSeverity.ERROR,
            message="The installed MCB curve does not match the required curve.",
            page_number=circuit.page_number,
            circuit_name=circuit.circuit_name,
            actual_value=circuit.mcb_curve.strip(),
            expected_value=context.required_mcb_curve.strip(),
            recommendation=(
                "Review the MCB curve and the VFD manufacturer protection requirements."
            ),
        )

    return CheckResult(
        rule_code="VFD_MCB_CURVE_001",
        severity=CheckSeverity.PASS,
        message="The installed MCB curve matches the required curve.",
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        actual_value=circuit.mcb_curve.strip(),
        expected_value=context.required_mcb_curve.strip(),
    )


def review_vfd_upstream_protection(
    circuit: VfdProtectionCircuitLike,
    context: ProtectionCheckContext,
) -> list[CheckResult]:
    """Run VFD upstream protection checks."""

    return [
        check_mcb_against_vfd_input_current(circuit, context),
        check_mcb_against_vfd_recommendation(circuit, context),
        check_mcb_curve(circuit, context),
    ]
