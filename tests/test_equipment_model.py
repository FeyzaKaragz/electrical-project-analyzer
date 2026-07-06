import pytest

from electrical_project_analyzer.domain.equipment import (
    Equipment,
    EquipmentCategory,
)


def test_equipment_creation() -> None:
    equipment = Equipment(
        tag="-Q1",
        category=EquipmentCategory.MCCB,
        manufacturer="ABB",
        model="XT1N 160",
        description="Main circuit breaker",
    )

    assert equipment.tag == "-Q1"
    assert equipment.category == EquipmentCategory.MCCB
    assert equipment.manufacturer == "ABB"
    assert equipment.model == "XT1N 160"


def test_empty_equipment_tag_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Equipment tag cannot be empty",
    ):
        Equipment(
            tag="",
            category=EquipmentCategory.MCB,
        )


def test_blank_manufacturer_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Manufacturer cannot be blank",
    ):
        Equipment(
            tag="-Q1",
            category=EquipmentCategory.MCCB,
            manufacturer="   ",
        )
