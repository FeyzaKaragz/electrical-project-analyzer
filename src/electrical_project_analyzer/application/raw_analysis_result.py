from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class RawProjectAnalysisResult:
    """Raw domain data extracted from one electrical project PDF."""

    project_rating: Any | None
    bom_items: tuple[Any, ...]
    motor_circuits: tuple[Any, ...]
