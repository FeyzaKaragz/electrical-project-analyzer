from dataclasses import dataclass

from electrical_project_analyzer.review.check_result import (
    CheckResult,
)
from electrical_project_analyzer.review.check_severity import (
    CheckSeverity,
)

STANDARD_CABLE_SECTIONS_MM2 = (
    1.5,
    2.5,
    4.0,
    6.0,
    10.0,
    16.0,
    25.0,
    35.0,
    50.0,
    70.0,
    95.0,
    120.0,
    150.0,
    185.0,
    240.0,
)


@dataclass(frozen=True, slots=True)
class ProtectiveConductorInput:
    """Data required for the simplified PE section check."""

    page_number: int | None
    circuit_name: str | None
    phase_section_mm2: float | None
    pe_section_mm2: float | None
    same_material: bool | None
    same_cable_or_enclosure: bool | None

    def __post_init__(self) -> None:
        if self.phase_section_mm2 is not None and self.phase_section_mm2 <= 0:
            raise ValueError("Phase conductor section must be greater than zero.")

        if self.pe_section_mm2 is not None and self.pe_section_mm2 <= 0:
            raise ValueError("PE conductor section must be greater than zero.")


def _next_standard_section(
    section_mm2: float,
) -> float:
    for standard_section in STANDARD_CABLE_SECTIONS_MM2:
        if standard_section >= section_mm2:
            return standard_section

    raise ValueError("Required PE section exceeds the supported standard section list.")


def calculate_simplified_minimum_pe_section(
    phase_section_mm2: float,
) -> float:
    """Calculate a simplified same-material PE section."""

    if phase_section_mm2 <= 0:
        raise ValueError("Phase conductor section must be greater than zero.")

    if phase_section_mm2 <= 16:
        return phase_section_mm2

    if phase_section_mm2 <= 35:
        return 16.0

    return _next_standard_section(phase_section_mm2 / 2)


def check_protective_conductor_section(
    data: ProtectiveConductorInput,
) -> CheckResult:
    """Check PE section using a simplified relationship."""

    if data.phase_section_mm2 is None or data.pe_section_mm2 is None:
        return CheckResult(
            rule_code="CABLE_PE_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "PE section cannot be checked because phase or PE section is missing."
            ),
            page_number=data.page_number,
            circuit_name=data.circuit_name,
            actual_value=data.pe_section_mm2,
            expected_value=("Phase and PE conductor sections"),
            recommendation=(
                "Extract or enter the PE conductor "
                "section before checking protective "
                "conductor sizing."
            ),
        )

    if data.same_material is not True:
        return CheckResult(
            rule_code="CABLE_PE_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The simplified PE check requires phase "
                "and PE conductors to use the same "
                "material."
            ),
            page_number=data.page_number,
            circuit_name=data.circuit_name,
            actual_value=str(data.same_material),
            expected_value="same_material=True",
            recommendation=(
                "Use a material-dependent PE calculation "
                "or provide matching conductor material "
                "information."
            ),
        )

    if data.same_cable_or_enclosure is not True:
        return CheckResult(
            rule_code="CABLE_PE_001",
            severity=CheckSeverity.REVIEW,
            message=(
                "The simplified PE check is not "
                "sufficient for a separate protective "
                "conductor installation."
            ),
            page_number=data.page_number,
            circuit_name=data.circuit_name,
            actual_value=str(data.same_cable_or_enclosure),
            expected_value=("same_cable_or_enclosure=True"),
            recommendation=(
                "Check minimum mechanical-protection "
                "requirements and the adiabatic "
                "fault-current calculation."
            ),
        )

    minimum_pe_section_mm2 = calculate_simplified_minimum_pe_section(
        data.phase_section_mm2
    )

    if data.pe_section_mm2 < minimum_pe_section_mm2:
        return CheckResult(
            rule_code="CABLE_PE_001",
            severity=CheckSeverity.ERROR,
            message=("PE conductor section is lower than the simplified minimum."),
            page_number=data.page_number,
            circuit_name=data.circuit_name,
            actual_value=(f"{data.pe_section_mm2:g} mm2"),
            expected_value=(f">= {minimum_pe_section_mm2:g} mm2"),
            recommendation=(
                "Increase the PE section or verify it "
                "with the approved PE sizing method and "
                "fault-disconnection calculation."
            ),
        )

    return CheckResult(
        rule_code="CABLE_PE_001",
        severity=CheckSeverity.PASS,
        message=("PE conductor section satisfies the simplified section check."),
        page_number=data.page_number,
        circuit_name=data.circuit_name,
        actual_value=(f"{data.pe_section_mm2:g} mm2"),
        expected_value=(f">= {minimum_pe_section_mm2:g} mm2"),
        recommendation=(
            "Confirm prospective fault current and "
            "protective-device disconnection time "
            "in the detailed design stage."
        ),
    )
