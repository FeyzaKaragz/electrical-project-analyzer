from electrical_project_analyzer.bom.project_equipment import (
    collect_project_equipment,
)
from electrical_project_analyzer.domain.circuit import (
    Circuit,
)
from electrical_project_analyzer.domain.equipment import (
    Equipment,
    EquipmentCategory,
)
from electrical_project_analyzer.domain.load import (
    Load,
    SupplyType,
)
from electrical_project_analyzer.domain.project import (
    Project,
)


def test_project_equipment_collection() -> None:
    load = Load(
        tag="-M1",
        description="Pump",
        power_kw=7.5,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.82,
        efficiency=0.90,
    )

    breaker = Equipment(
        tag="-Q1",
        category=EquipmentCategory.MCB,
        manufacturer="ABB",
        model="S203-C32",
    )

    vfd = Equipment(
        tag="-FC1",
        category=EquipmentCategory.VFD,
        manufacturer="Danfoss",
        model="FC-280",
    )

    circuit = Circuit(
        circuit_id="CIR-001",
        description="Pump Feeder",
        load=load,
        protection_device=breaker,
    )

    circuit.add_equipment(vfd)

    project = Project(name="Test Project")

    project.add_circuit(circuit)

    result = collect_project_equipment(project)

    assert len(result) == 2

    tags = {equipment.tag for equipment in result}

    assert "-Q1" in tags
    assert "-FC1" in tags
