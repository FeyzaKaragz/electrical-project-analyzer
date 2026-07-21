from typing import Protocol

from electrical_project_analyzer.application.analysis_result import (
    BomViewRow,
    MotorCircuitViewRow,
    ProjectSummaryData,
)
from electrical_project_analyzer.domain.bom import BomItem


class ProjectRatingLike(Protocol):
    """Project-rating fields required by the desktop mapper."""

    project_name: str | None
    project_id: str | None
    total_power_kw: float | None
    rated_current_a: float | None
    rated_voltage_v: float | None
    control_voltage_v: float | None
    frequency_hz: float | None
    earthing_type: str | None
    ip_rating: str | None


class MotorCircuitLike(Protocol):
    """Motor-circuit fields required by the desktop mapper."""

    page_number: int
    circuit_name: str | None
    motor_tag: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None
    motor_cable_tag: str | None
    motor_cable_section_mm2: float | None
    motor_cable_type: str | None
    mcb_model: str | None
    mcb_current_a: float | None
    elcb_model: str | None
    elcb_current_a: float | None
    vfd_model: str | None
    vfd_power_kw: float | None
    vfd_current_a: float | None


def _to_display_text(value: object) -> str:
    """Convert an enum-like value into display text."""

    raw_value = getattr(
        value,
        "value",
        value,
    )

    return str(raw_value)


def to_project_summary(
    project_rating: ProjectRatingLike | None,
) -> ProjectSummaryData:
    """Convert project-rating data into desktop summary data."""

    if project_rating is None:
        return ProjectSummaryData()

    return ProjectSummaryData(
        project_name=project_rating.project_name,
        project_id=project_rating.project_id,
        total_power_kw=project_rating.total_power_kw,
        rated_current_a=project_rating.rated_current_a,
        rated_voltage_v=project_rating.rated_voltage_v,
        control_voltage_v=project_rating.control_voltage_v,
        frequency_hz=project_rating.frequency_hz,
        earthing_type=project_rating.earthing_type,
        ip_rating=project_rating.ip_rating,
    )


def to_bom_view_row(
    item: BomItem,
) -> BomViewRow:
    """Convert one domain BOM item into a desktop table row."""

    return BomViewRow(
        category=_to_display_text(item.category),
        manufacturer=item.manufacturer,
        model=item.model,
        description=item.description,
        quantity=item.quantity,
        source_page=None,
        review_status=None,
    )


def to_motor_circuit_row(
    circuit: MotorCircuitLike,
) -> MotorCircuitViewRow:
    """Convert one motor circuit into a desktop table row."""

    return MotorCircuitViewRow(
        page_number=circuit.page_number,
        circuit_name=circuit.circuit_name,
        motor_tag=circuit.motor_tag,
        motor_power_kw=circuit.motor_power_kw,
        motor_current_a=circuit.motor_current_a,
        motor_voltage_v=circuit.motor_voltage_v,
        vfd_model=circuit.vfd_model,
        vfd_power_kw=circuit.vfd_power_kw,
        vfd_current_a=circuit.vfd_current_a,
        mcb_model=circuit.mcb_model,
        mcb_current_a=circuit.mcb_current_a,
        elcb_model=circuit.elcb_model,
        elcb_current_a=circuit.elcb_current_a,
        cable_tag=circuit.motor_cable_tag,
        cable_type=circuit.motor_cable_type,
        cable_section_mm2=(circuit.motor_cable_section_mm2),
    )
