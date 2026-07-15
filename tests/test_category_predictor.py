from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)
from electrical_project_analyzer.drawing.category_predictor import (
    predict_category_from_tag,
)


def test_predict_mcb_from_q_tag() -> None:
    assert predict_category_from_tag("-Q1") == EquipmentCategory.MCB

    assert predict_category_from_tag("Q2") == EquipmentCategory.MCB


def test_predict_vfd_from_fc_tag() -> None:
    assert predict_category_from_tag("-FC1") == EquipmentCategory.VFD


def test_predict_contactor_from_k_tag() -> None:
    assert predict_category_from_tag("-K1") == EquipmentCategory.CONTACTOR


def test_predict_motor_from_m_tag() -> None:
    assert predict_category_from_tag("-M1") == EquipmentCategory.MOTOR


def test_predict_power_supply_from_ps_tag() -> None:
    assert predict_category_from_tag("-PS1") == EquipmentCategory.POWER_SUPPLY


def test_unknown_tag_returns_other() -> None:
    assert predict_category_from_tag("-UNKNOWN1") == EquipmentCategory.OTHER
