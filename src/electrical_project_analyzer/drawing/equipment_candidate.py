from dataclasses import dataclass

from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)


@dataclass(frozen=True)
class EquipmentCandidate:
    """Represents a possible equipment item extracted from drawing text."""

    tag: str
    source_text: DrawingText
    manufacturer: str | None = None
    model: str | None = None
    confidence: float = 0.0

    def __post_init__(self) -> None:
        if not self.tag.strip():
            raise ValueError("Equipment candidate tag cannot be empty.")

        if not 0 <= self.confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1.")
