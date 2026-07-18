import re

from electrical_project_analyzer.domain.project_rating import (
    ProjectRating,
)
from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.page_text import (
    get_page_text,
)

NUMBER_PATTERN = r"(\d+(?:[.,]\d+)?)"


def parse_project_rating(
    texts: list[DrawingText],
    cover_page_number: int = 1,
) -> ProjectRating:
    """Parse project ratings from the PDF cover page."""

    page_text = get_page_text(
        texts,
        page_number=cover_page_number,
    )

    return ProjectRating(
        project_name=_extract_text_value(
            page_text,
            label="Project Name",
            stop_labels=[
                "Project Model",
                "Project Description",
            ],
        ),
        project_id=_extract_project_id(page_text),
        total_power_kw=_extract_number(
            page_text,
            rf"Total\s+Power\s+{NUMBER_PATTERN}\s*kW",
        ),
        rated_current_a=_extract_number(
            page_text,
            rf"Rated\s+Current\s+{NUMBER_PATTERN}\s*A",
        ),
        rated_voltage_v=_extract_number(
            page_text,
            rf"Rated\s+Voltage.*?{NUMBER_PATTERN}\s*V",
        ),
        control_voltage_v=_extract_number(
            page_text,
            rf"Rated\s+Control\s+Voltage\s+{NUMBER_PATTERN}\s*V",
        ),
        frequency_hz=_extract_number(
            page_text,
            rf"Frequency\s+{NUMBER_PATTERN}\s*Hz",
        ),
        earthing_type=_extract_regex_group(
            page_text,
            r"Type\s+of\s+Earthing\s+([A-Z0-9/\-]+)",
        ),
        ip_rating=_extract_regex_group(
            page_text,
            r"IP\s+Rate\s+(IP\d+)",
        ),
    )


def _extract_number(
    text: str,
    pattern: str,
) -> float | None:
    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return float(match.group(1).replace(",", "."))


def _extract_regex_group(
    text: str,
    pattern: str,
) -> str | None:
    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return match.group(1).strip()


def _extract_project_id(
    text: str,
) -> str | None:
    match = re.search(
        r"\bMAT-[A-Z0-9\-]+\b",
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return match.group(0)


def _extract_text_value(
    text: str,
    label: str,
    stop_labels: list[str],
) -> str | None:
    stop_pattern = "|".join(re.escape(stop_label) for stop_label in stop_labels)

    pattern = (
        rf"{re.escape(label)}\s+"
        rf"(.+?)"
        rf"(?=\s+(?:{stop_pattern})\s+)"
    )

    match = re.search(
        pattern,
        text,
        flags=re.IGNORECASE,
    )

    if match is None:
        return None

    return match.group(1).strip()
