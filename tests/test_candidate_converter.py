from electrical_project_analyzer.domain.equipment import (
    EquipmentCategory,
)
from electrical_project_analyzer.drawing.candidate_converter import (
    convert_candidate_to_equipment,
    convert_candidates_to_equipment,
)
from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)


def _source_text() -> DrawingText:
    return DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )


def test_convert_candidate_to_equipment() -> None:
    candidate = EquipmentCandidate(
        tag="-Q1",
        source_text=_source_text(),
        manufacturer="ABB",
        model="S203-C32",
        confidence=1.0,
    )

    equipment = convert_candidate_to_equipment(candidate)

    assert equipment is not None
    assert equipment.tag == "-Q1"
    assert equipment.category == EquipmentCategory.MCB
    assert equipment.manufacturer == "ABB"
    assert equipment.model == "S203-C32"


def test_candidate_without_model_is_skipped() -> None:
    candidate = EquipmentCandidate(
        tag="-Q1",
        source_text=_source_text(),
        manufacturer="ABB",
        model=None,
        confidence=0.65,
    )

    equipment = convert_candidate_to_equipment(candidate)

    assert equipment is None


def test_convert_candidates_to_equipment() -> None:
    valid_candidate = EquipmentCandidate(
        tag="-Q1",
        source_text=_source_text(),
        manufacturer="ABB",
        model="S203-C32",
        confidence=1.0,
    )

    invalid_candidate = EquipmentCandidate(
        tag="-Q2",
        source_text=_source_text(),
        manufacturer="ABB",
        model=None,
        confidence=0.65,
    )

    equipment_list = convert_candidates_to_equipment(
        [
            valid_candidate,
            invalid_candidate,
        ]
    )

    assert len(equipment_list) == 1
    assert equipment_list[0].tag == "-Q1"
