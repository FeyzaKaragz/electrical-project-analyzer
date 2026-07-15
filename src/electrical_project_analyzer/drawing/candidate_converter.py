from electrical_project_analyzer.domain.equipment import (
    Equipment,
)
from electrical_project_analyzer.drawing.category_predictor import (
    predict_category_from_tag,
)
from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)


def convert_candidate_to_equipment(
    candidate: EquipmentCandidate,
) -> Equipment | None:
    """Convert an equipment candidate into an Equipment object."""

    if candidate.manufacturer is None:
        return None

    if candidate.model is None:
        return None

    category = predict_category_from_tag(candidate.tag)

    return Equipment(
        tag=candidate.tag,
        category=category,
        manufacturer=candidate.manufacturer,
        model=candidate.model,
        description=None,
    )


def convert_candidates_to_equipment(
    candidates: list[EquipmentCandidate],
) -> list[Equipment]:
    """Convert valid equipment candidates into equipment objects."""

    equipment_list: list[Equipment] = []

    for candidate in candidates:
        equipment = convert_candidate_to_equipment(candidate)

        if equipment is None:
            continue

        equipment_list.append(equipment)

    return equipment_list
