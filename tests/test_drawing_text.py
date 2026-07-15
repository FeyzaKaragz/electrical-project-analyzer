import pytest

from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


def test_drawing_text_creation() -> None:
    item = DrawingText(
        text="-Q1",
        page_number=1,
        x0=100.0,
        y0=200.0,
        x1=130.0,
        y1=215.0,
    )

    assert item.text == "-Q1"
    assert item.page_number == 1
    assert item.x0 == 100.0


def test_empty_text_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Drawing text cannot be empty",
    ):
        DrawingText(
            text="",
            page_number=1,
            x0=100.0,
            y0=200.0,
            x1=130.0,
            y1=215.0,
        )


def test_invalid_page_number_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Page number must be greater than zero",
    ):
        DrawingText(
            text="-Q1",
            page_number=0,
            x0=100.0,
            y0=200.0,
            x1=130.0,
            y1=215.0,
        )


def test_invalid_x_coordinates_are_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="x1 must be greater than or equal to x0",
    ):
        DrawingText(
            text="-Q1",
            page_number=1,
            x0=130.0,
            y0=200.0,
            x1=100.0,
            y1=215.0,
        )
