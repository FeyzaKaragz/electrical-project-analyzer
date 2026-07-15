from dataclasses import dataclass


@dataclass(frozen=True)
class DrawingText:
    """Represents extracted text from a drawing with coordinates."""

    text: str
    page_number: int
    x0: float
    y0: float
    x1: float
    y1: float

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("Drawing text cannot be empty.")

        if self.page_number <= 0:
            raise ValueError("Page number must be greater than zero.")

        if self.x1 < self.x0:
            raise ValueError("x1 must be greater than or equal to x0.")

        if self.y1 < self.y0:
            raise ValueError("y1 must be greater than or equal to y0.")
