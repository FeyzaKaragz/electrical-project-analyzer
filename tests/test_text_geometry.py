from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.text_geometry import (
    calculate_distance,
    find_nearby_texts,
    get_text_center,
)


def test_text_center() -> None:
    item = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=200,
        x1=140,
        y1=220,
    )

    assert get_text_center(item) == (120, 210)


def test_distance_between_texts() -> None:
    first = DrawingText(
        text="-Q1",
        page_number=1,
        x0=0,
        y0=0,
        x1=10,
        y1=10,
    )

    second = DrawingText(
        text="ABB",
        page_number=1,
        x0=30,
        y0=40,
        x1=40,
        y1=50,
    )

    distance = calculate_distance(
        first,
        second,
    )

    assert distance > 0


def test_find_nearby_texts() -> None:
    source = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100,
        y0=100,
        x1=120,
        y1=110,
    )

    near = DrawingText(
        text="ABB",
        page_number=1,
        x0=130,
        y0=100,
        x1=160,
        y1=110,
    )

    far = DrawingText(
        text="S203-C32",
        page_number=1,
        x0=500,
        y0=500,
        x1=560,
        y1=510,
    )

    other_page = DrawingText(
        text="Danfoss",
        page_number=2,
        x0=130,
        y0=100,
        x1=160,
        y1=110,
    )

    nearby = find_nearby_texts(
        source=source,
        candidates=[
            source,
            near,
            far,
            other_page,
        ],
        max_distance=100,
    )

    assert nearby == [near]
