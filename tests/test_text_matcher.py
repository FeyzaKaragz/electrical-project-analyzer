from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.text_matcher import (
    calculate_text_match_score,
    is_right_of,
    is_same_line,
    select_best_text_match,
)


def test_same_line_detection() -> None:
    source = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )

    target = DrawingText(
        text="ABB",
        page_number=1,
        x0=130,
        y0=101,
        x1=160,
        y1=111,
    )

    assert is_same_line(
        source,
        target,
    )


def test_right_of_detection() -> None:
    source = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )

    target = DrawingText(
        text="ABB",
        page_number=1,
        x0=130,
        y0=100,
        x1=160,
        y1=110,
    )

    assert is_right_of(
        source,
        target,
    )


def test_text_match_score() -> None:
    source = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )

    target = DrawingText(
        text="ABB",
        page_number=1,
        x0=130,
        y0=100,
        x1=160,
        y1=110,
    )

    score = calculate_text_match_score(
        source=source,
        target=target,
        max_distance=200,
    )

    assert score > 0.7


def test_select_best_text_match_prefers_same_line() -> None:
    source = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )

    wrong_but_near = DrawingText(
        text="WRONG-1",
        page_number=1,
        x0=105,
        y0=140,
        x1=160,
        y1=150,
    )

    correct_same_line = DrawingText(
        text="S203-C32",
        page_number=1,
        x0=170,
        y0=100,
        x1=230,
        y1=110,
    )

    match = select_best_text_match(
        source=source,
        candidates=[
            wrong_but_near,
            correct_same_line,
        ],
        predicate=lambda text: "-" in text,
        max_distance=200,
    )

    assert match is not None
    assert match.item.text == "S203-C32"
