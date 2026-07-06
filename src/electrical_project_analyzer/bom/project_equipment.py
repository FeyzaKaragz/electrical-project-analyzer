from electrical_project_analyzer.domain.equipment import (
    Equipment,
)
from electrical_project_analyzer.domain.project import (
    Project,
)


def collect_project_equipment(
    project: Project,
) -> list[Equipment]:
    """Collect all equipment instances from project circuits."""

    equipment_list: list[Equipment] = []

    for circuit in project.circuits:
        if circuit.protection_device is not None:
            equipment_list.append(circuit.protection_device)

        equipment_list.extend(circuit.equipment)

    return equipment_list
