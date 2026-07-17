from electrical_project_analyzer.drawing.candidate_extractor import (
    extract_equipment_candidates,
)
from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


def test_extractor_prefers_same_line_model() -> None:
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
            text="WRONG-1",
            page_number=1,
            x0=105,
            y0=140,
            x1=160,
            y1=150,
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
    assert candidates[0].model == "S203-C32"
