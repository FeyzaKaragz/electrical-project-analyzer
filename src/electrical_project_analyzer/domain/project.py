from dataclasses import dataclass, field

from electrical_project_analyzer.domain.circuit import (
    Circuit,
)


@dataclass
class Project:
    """Represents an electrical project."""

    name: str
    circuits: list[Circuit] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Project name cannot be empty.")

    def add_circuit(
        self,
        circuit: Circuit,
    ) -> None:
        self.circuits.append(circuit)
