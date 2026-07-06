import json
from pathlib import Path
from typing import Any

from electrical_project_analyzer.domain.circuit import Circuit
from electrical_project_analyzer.domain.equipment import (
    Equipment,
    EquipmentCategory,
)
from electrical_project_analyzer.domain.load import (
    Load,
    SupplyType,
)
from electrical_project_analyzer.domain.project import Project


def load_project_from_json(
    file_path: Path,
) -> Project:
    """Load a project definition from a JSON file."""

    with file_path.open(
        mode="r",
        encoding="utf-8",
    ) as file:
        raw_data: dict[str, Any] = json.load(file)

    project = Project(name=raw_data["project_name"])

    for circuit_data in raw_data["circuits"]:
        load_data = circuit_data["load"]

        load = Load(
            tag=load_data["tag"],
            description=load_data["description"],
            power_kw=load_data["power_kw"],
            voltage_v=load_data["voltage_v"],
            supply_type=SupplyType(load_data["supply_type"]),
            power_factor=load_data.get(
                "power_factor",
                1.0,
            ),
            efficiency=load_data.get(
                "efficiency",
                1.0,
            ),
            demand_factor=load_data.get(
                "demand_factor",
                1.0,
            ),
        )

        protection_data = circuit_data.get("protection_device")

        protection_device = None

        if protection_data is not None:
            protection_device = Equipment(
                tag=protection_data["tag"],
                category=EquipmentCategory(protection_data["category"]),
                manufacturer=protection_data.get("manufacturer"),
                model=protection_data.get("model"),
                description=protection_data.get("description"),
            )

        circuit = Circuit(
            circuit_id=circuit_data["circuit_id"],
            description=circuit_data["description"],
            load=load,
            protection_device=protection_device,
        )

        for equipment_data in circuit_data.get(
            "equipment",
            [],
        ):
            equipment = Equipment(
                tag=equipment_data["tag"],
                category=EquipmentCategory(equipment_data["category"]),
                manufacturer=equipment_data.get("manufacturer"),
                model=equipment_data.get("model"),
                description=equipment_data.get("description"),
            )

            circuit.add_equipment(equipment)

        project.add_circuit(circuit)

    return project
