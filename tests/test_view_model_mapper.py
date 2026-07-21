from dataclasses import dataclass

from electrical_project_analyzer.application.view_model_mapper import (
    to_bom_view_row,
    to_motor_circuit_row,
    to_project_summary,
)
from electrical_project_analyzer.domain.bom import BomItem
from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


@dataclass
class ProjectRatingStub:
    project_name: str | None = "Test Panel"
    project_id: str | None = "TEST-001"
    total_power_kw: float | None = 12.5
    rated_current_a: float | None = 22.0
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
    motor_cable_section_mm2: float | None = 4.0
    motor_cable_type: str | None = "2XSLCH-JB"
    mcb_model: str | None = "S203-C25"
    mcb_current_a: float | None = 25.0
    elcb_model: str | None = "F204 B-25/0.03"
    elcb_current_a: float | None = 25.0
    vfd_model: str | None = "WD770-13A-4"
    vfd_power_kw: float | None = 5.5
    vfd_current_a: float | None = 13.0


def test_project_rating_maps_to_summary() -> None:
    summary = to_project_summary(ProjectRatingStub())

    assert summary.project_name == "Test Panel"
    assert summary.project_id == "TEST-001"
    assert summary.total_power_kw == 12.5
    assert summary.rated_current_a == 22.0
    assert summary.rated_voltage_v == 400.0
    assert summary.control_voltage_v == 24.0
    assert summary.frequency_hz == 50.0
    assert summary.earthing_type == "TN-S"
    assert summary.ip_rating == "IP54"


def test_missing_project_rating_returns_empty_summary() -> None:
    summary = to_project_summary(None)

    assert summary.project_name is None
    assert summary.project_id is None
    assert summary.total_power_kw is None
    assert summary.rated_current_a is None
    assert summary.rated_voltage_v is None


def test_bom_item_maps_to_bom_view_row() -> None:
    category = next(iter(EquipmentCategory))

    item = BomItem(
        manufacturer="ABB",
        model="S203-C25",
        category=category,
        description="Three-pole circuit breaker",
        quantity=2,
    )

    row = to_bom_view_row(item)

    assert row.category == str(category.value)
    assert row.manufacturer == "ABB"
    assert row.model == "S203-C25"
    assert row.description == ("Three-pole circuit breaker")
    assert row.quantity == 2
    assert row.source_page is None
    assert row.review_status is None


def test_motor_circuit_maps_to_view_row() -> None:
    row = to_motor_circuit_row(MotorCircuitStub())

    assert row.page_number == 3
    assert row.circuit_name == "ODS-1000 Pump"
    assert row.motor_tag == "-3M1"
    assert row.motor_power_kw == 4.0
    assert row.motor_current_a == 7.23
    assert row.motor_voltage_v == 400.0
    assert row.vfd_model == "WD770-13A-4"
    assert row.vfd_power_kw == 5.5
    assert row.vfd_current_a == 13.0
    assert row.mcb_model == "S203-C25"
    assert row.mcb_current_a == 25.0
    assert row.elcb_model == "F204 B-25/0.03"
    assert row.elcb_current_a == 25.0
    assert row.cable_tag == "-3W1"
    assert row.cable_type == "2XSLCH-JB"
    assert row.cable_section_mm2 == 4.0
