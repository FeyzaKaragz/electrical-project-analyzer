from collections.abc import Callable
from dataclasses import dataclass

from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.text_geometry import (
    calculate_distance,
    get_text_center,
)


@dataclass(frozen=True)
class TextMatch:
    """Represents a matched text item with a score."""

    item: DrawingText
    score: float


def is_same_line(
    source: DrawingText,
    target: DrawingText,
) -> bool:
    """Return True if two text items are likely on the same line."""

    _, source_y = get_text_center(source)
    _, target_y = get_text_center(target)

    source_height = source.y1 - source.y0
    target_height = target.y1 - target.y0

    tolerance = max(
        source_height,
        target_height,
        8.0,
    )

    return abs(source_y - target_y) <= tolerance


def is_right_of(
    source: DrawingText,
    target: DrawingText,
) -> bool:
    """Return True if target text is positioned to the right of source."""

    tolerance = 3.0

    return target.x0 >= source.x1 - tolerance


def calculate_text_match_score(
    source: DrawingText,
    target: DrawingText,
    max_distance: float,
) -> float:
    """Calculate matching score between source and target text."""

    distance = calculate_distance(
        source,
        target,
    )

    if distance > max_distance:
        return 0.0

    distance_score = 1 - (distance / max_distance)

    score = distance_score * 0.6

    if is_same_line(
        source,
        target,
    ):
        score += 0.3

    if is_right_of(
        source,
        target,
    ):
        score += 0.1

    return round(
        min(score, 1.0),
        3,
    )


def select_best_text_match(
    source: DrawingText,
    candidates: list[DrawingText],
    predicate: Callable[[str], bool],
    max_distance: float,
) -> TextMatch | None:
    """Select the best matching nearby text using score."""

    matches: list[TextMatch] = []

    for candidate in candidates:
        if candidate == source:
            continue

        if candidate.page_number != source.page_number:
            continue

        if not predicate(candidate.text):
            continue

        score = calculate_text_match_score(
            source=source,
            target=candidate,
            max_distance=max_distance,
        )

        if score <= 0:
            continue

        matches.append(
            TextMatch(
                item=candidate,
                score=score,
            )
        )

    if not matches:
        return None

    return sorted(
        matches,
        key=lambda match: match.score,
        reverse=True,
    )[0]
