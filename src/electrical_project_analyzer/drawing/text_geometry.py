from math import sqrt

from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


def get_text_center(
    item: DrawingText,
) -> tuple[float, float]:
    """Return center point of a DrawingText item."""

    center_x = (item.x0 + item.x1) / 2
    center_y = (item.y0 + item.y1) / 2

    return center_x, center_y


def calculate_distance(
    first: DrawingText,
    second: DrawingText,
) -> float:
    """Calculate distance between two DrawingText center points."""

    first_x, first_y = get_text_center(first)
    second_x, second_y = get_text_center(second)

    return sqrt((second_x - first_x) ** 2 + (second_y - first_y) ** 2)


def find_nearby_texts(
    source: DrawingText,
    candidates: list[DrawingText],
    max_distance: float,
) -> list[DrawingText]:
    """Find text items close to the source text."""

    nearby: list[DrawingText] = []

    for candidate in candidates:
        if candidate == source:
            continue

        if candidate.page_number != source.page_number:
            continue

        distance = calculate_distance(
            source,
            candidate,
        )

        if distance <= max_distance:
            nearby.append(candidate)

    return sorted(
        nearby,
        key=lambda item: calculate_distance(
            source,
            item,
        ),
    )
