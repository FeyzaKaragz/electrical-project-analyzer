from electrical_project_analyzer.bom.aggregator import (
    create_bom,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
    EquipmentCategory,
)


def test_same_equipment_is_grouped() -> None:
    equipment_list = [
        Equipment(
            tag="-Q1",
            category=EquipmentCategory.MCB,
            manufacturer="ABB",
            model="S203-C32",
            description="3-pole MCB",
        ),
        Equipment(
            tag="-Q2",
            category=EquipmentCategory.MCB,
            manufacturer="ABB",
            model="S203-C32",
            description="3-pole MCB",
        ),
        Equipment(
            tag="-Q3",
            category=EquipmentCategory.MCB,
            manufacturer="ABB",
            model="S203-C32",
            description="3-pole MCB",
        ),
    ]

    bom = create_bom(equipment_list)

    assert len(bom) == 1
    assert bom[0].manufacturer == "ABB"
    assert bom[0].model == "S203-C32"
    assert bom[0].quantity == 3


def test_different_models_create_separate_rows() -> None:
    equipment_list = [
        Equipment(
            tag="-Q1",
            category=EquipmentCategory.MCB,
            manufacturer="ABB",
            model="S203-C32",
        ),
        Equipment(
            tag="-Q2",
            category=EquipmentCategory.MCB,
            manufacturer="ABB",
            model="S203-C16",
        ),
    ]

    bom = create_bom(equipment_list)

    assert len(bom) == 2


def test_case_difference_is_grouped() -> None:
    equipment_list = [
        Equipment(
            tag="-K1",
            category=EquipmentCategory.CONTACTOR,
            manufacturer="ABB",
            model="AF16-30-10",
        ),
        Equipment(
            tag="-K2",
            category=EquipmentCategory.CONTACTOR,
            manufacturer="abb",
            model="af16-30-10",
        ),
    ]

    bom = create_bom(equipment_list)

    assert len(bom) == 1
    assert bom[0].quantity == 2


def test_equipment_without_model_is_skipped() -> None:
    equipment_list = [
        Equipment(
            tag="-Q1",
            category=EquipmentCategory.MCB,
            manufacturer="ABB",
            model=None,
        )
    ]

    bom = create_bom(equipment_list)

    assert bom == []
