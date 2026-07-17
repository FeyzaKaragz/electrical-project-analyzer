from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)
from electrical_project_analyzer.drawing.text_geometry import (
    find_nearby_texts,
)
from electrical_project_analyzer.drawing.text_matcher import (
    select_best_text_match,
)
from electrical_project_analyzer.drawing.text_patterns import (
    is_manufacturer_text,
    is_model_text,
    is_tag_text,
)


def extract_equipment_candidates(
    texts: list[DrawingText],
    max_distance: float = 120.0,
) -> list[EquipmentCandidate]:
    """Extract possible equipment candidates from drawing texts."""

    candidates: list[EquipmentCandidate] = []

    tag_texts = [item for item in texts if is_tag_text(item.text)]

    for tag_text in tag_texts:
        nearby_texts = find_nearby_texts(
            source=tag_text,
            candidates=texts,
            max_distance=max_distance,
        )

        manufacturer_match = select_best_text_match(
            source=tag_text,
            candidates=nearby_texts,
            predicate=is_manufacturer_text,
            max_distance=max_distance,
        )

        model_match = select_best_text_match(
            source=tag_text,
            candidates=nearby_texts,
            predicate=is_model_text,
            max_distance=max_distance,
        )

        manufacturer = (
            manufacturer_match.item.text if manufacturer_match is not None else None
        )

        model = model_match.item.text if model_match is not None else None

        confidence = _calculate_candidate_confidence(
            manufacturer=manufacturer,
            model=model,
        )

        candidates.append(
            EquipmentCandidate(
                tag=tag_text.text,
                source_text=tag_text,
                manufacturer=manufacturer,
                model=model,
                confidence=confidence,
            )
        )

    return candidates


def _calculate_candidate_confidence(
    manufacturer: str | None,
    model: str | None,
) -> float:
    confidence = 0.4

    if manufacturer is not None:
        confidence += 0.25

    if model is not None:
        confidence += 0.35

    return round(
        confidence,
        2,
    )
