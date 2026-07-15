from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)


def predict_category_from_tag(
    tag: str,
) -> EquipmentCategory:
    """Predict equipment category from tag prefix."""

    normalized_tag = tag.strip().upper().replace("=", "").replace("+", "")

    normalized_tag = normalized_tag.lstrip("-")

    if normalized_tag.startswith("FC"):
        return EquipmentCategory.VFD

    if normalized_tag.startswith("PS"):
        return EquipmentCategory.POWER_SUPPLY

    if normalized_tag.startswith("TR"):
        return EquipmentCategory.TRANSFORMER

    if normalized_tag.startswith("Q"):
        return EquipmentCategory.MCB

    if normalized_tag.startswith("F"):
        return EquipmentCategory.OVERLOAD_RELAY

    if normalized_tag.startswith("K"):
        return EquipmentCategory.CONTACTOR

    if normalized_tag.startswith("M"):
        return EquipmentCategory.MOTOR

    if normalized_tag.startswith("A"):
        return EquipmentCategory.PLC

    if normalized_tag.startswith("W"):
        return EquipmentCategory.OTHER

    if normalized_tag.startswith("X"):
        return EquipmentCategory.RELAY

    return EquipmentCategory.OTHER
