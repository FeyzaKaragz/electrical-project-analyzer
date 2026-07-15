from electrical_project_analyzer.drawing.candidate_extractor import (
    extract_equipment_candidates,
)
from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


def test_extract_equipment_candidate_with_brand_and_model() -> None:
    texts = [
        DrawingText(
            text="-Q1",
            page_number=1,
            x0=100,
            y0=100,
            x1=120,
            y1=110,
        ),
        DrawingText(
            text="ABB",
            page_number=1,
            x0=130,
            y0=100,
            x1=160,
            y1=110,
        ),
        DrawingText(
            text="S203-C32",
            page_number=1,
            x0=170,
            y0=100,
            x1=230,
            y1=110,
        ),
    ]

    candidates = extract_equipment_candidates(
        texts,
        max_distance=200,
    )

    assert len(candidates) == 1

    candidate = candidates[0]

    assert candidate.tag == "-Q1"
    assert candidate.manufacturer == "ABB"
    assert candidate.model == "S203-C32"
    assert candidate.confidence == 1.0


def test_extract_candidate_without_model() -> None:
    texts = [
        DrawingText(
            text="-K1",
            page_number=1,
            x0=100,
            y0=100,
            x1=120,
            y1=110,
        ),
        DrawingText(
            text="ABB",
            page_number=1,
            x0=130,
            y0=100,
            x1=160,
            y1=110,
        ),
    ]

    candidates = extract_equipment_candidates(
        texts,
        max_distance=100,
    )

    assert len(candidates) == 1
    assert candidates[0].tag == "-K1"
    assert candidates[0].manufacturer == "ABB"
    assert candidates[0].model is None
    assert candidates[0].confidence == 0.65
