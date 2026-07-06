from pathlib import Path

from electrical_project_analyzer.domain.load import (
    SupplyType,
)
from electrical_project_analyzer.io.project_loader import (
    load_project_from_json,
)


def test_project_loader() -> None:
    file_path = Path("data/sample_project.json")

    project = load_project_from_json(file_path)

    assert project.name == ("Filtration System Panel")

    assert len(project.circuits) == 4

    first_circuit = project.circuits[0]

    assert first_circuit.circuit_id == ("CIR-001")

    assert first_circuit.load.tag == "-M1"

    assert first_circuit.load.power_kw == 7.5

    assert first_circuit.load.supply_type == SupplyType.AC_THREE_PHASE
