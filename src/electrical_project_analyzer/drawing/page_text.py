from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


def get_page_text(
    texts: list[DrawingText],
    page_number: int,
) -> str:
    """Return normalized plain text for one PDF page."""

    page_items = [item for item in texts if item.page_number == page_number]

    ordered_items = sorted(
        page_items,
        key=lambda item: (
            round(item.y0, 1),
            item.x0,
        ),
    )

    return " ".join(item.text.strip() for item in ordered_items if item.text.strip())


def get_page_items(
    texts: list[DrawingText],
    page_number: int,
) -> list[DrawingText]:
    """Return drawing text items belonging to one PDF page."""

    return [item for item in texts if item.page_number == page_number]
