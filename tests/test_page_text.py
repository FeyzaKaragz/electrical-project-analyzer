from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.page_text import (
    get_page_text,
)


def test_get_page_text_orders_items() -> None:
    texts = [
        DrawingText(
            text="22A",
            page_number=1,
            x0=200,
            y0=100,
            x1=220,
            y1=110,
        ),
        DrawingText(
            text="Rated Current",
            page_number=1,
            x0=100,
            y0=100,
            x1=180,
            y1=110,
        ),
        DrawingText(
            text="Other Page",
            page_number=2,
            x0=100,
            y0=100,
            x1=180,
            y1=110,
        ),
    ]

    result = get_page_text(
        texts,
        page_number=1,
    )

    assert result == "Rated Current 22A"
