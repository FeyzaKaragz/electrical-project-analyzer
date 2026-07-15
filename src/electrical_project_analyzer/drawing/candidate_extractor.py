from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)
from electrical_project_analyzer.drawing.text_geometry import (
    find_nearby_texts,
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

        manufacturer = _find_first_manufacturer(nearby_texts)

        model = _find_first_model(nearby_texts)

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


def _find_first_manufacturer(
    nearby_texts: list[DrawingText],
) -> str | None:
    for item in nearby_texts:
        if is_manufacturer_text(item.text):
            return item.text

    return None


def _find_first_model(
    nearby_texts: list[DrawingText],
) -> str | None:
    for item in nearby_texts:
        if is_model_text(item.text):
            return item.text

    return None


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
