import pytest

from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.equipment_candidate import (
    EquipmentCandidate,
)


def test_equipment_candidate_creation() -> None:
    source_text = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100.0,
        y0=200.0,
        x1=130.0,
        y1=215.0,
    )

    candidate = EquipmentCandidate(
        tag="-Q1",
        source_text=source_text,
        manufacturer="ABB",
        model="S203-C32",
        confidence=0.75,
    )

    assert candidate.tag == "-Q1"
    assert candidate.manufacturer == "ABB"
    assert candidate.model == "S203-C32"
    assert candidate.confidence == 0.75


def test_empty_candidate_tag_is_rejected() -> None:
    source_text = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100.0,
        y0=200.0,
        x1=130.0,
        y1=215.0,
    )

    with pytest.raises(
        ValueError,
        match="Equipment candidate tag cannot be empty",
    ):
        EquipmentCandidate(
            tag="",
            source_text=source_text,
        )


def test_invalid_confidence_is_rejected() -> None:
    source_text = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100.0,
        y0=200.0,
        x1=130.0,
        y1=215.0,
    )

    with pytest.raises(
        ValueError,
        match="Confidence must be between 0 and 1",
    ):
        EquipmentCandidate(
            tag="-Q1",
            source_text=source_text,
            confidence=1.5,
        )
