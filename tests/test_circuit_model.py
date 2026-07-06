from electrical_project_analyzer.domain.cable import (
    Cable,
    CableInsulation,
    ConductorMaterial,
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


def test_motor_circuit_creation() -> None:
    motor_load = Load(
        tag="-M1",
        description="Circulation Pump",
        power_kw=7.5,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.82,
        efficiency=0.90,
    )

    motor_cable = Cable(
        tag="-W1",
        cores=4,
        section_mm2=4.0,
        material=ConductorMaterial.COPPER,
        insulation=CableInsulation.XLPE,
        length_m=38,
        cable_type="N2XH-J",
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
        description="Main circulation pump feeder",
        load=motor_load,
        cable=motor_cable,
        protection_device=breaker,
    )

    circuit.add_equipment(vfd)

    assert circuit.circuit_id == "CIR-001"
    assert circuit.load.tag == "-M1"
    assert circuit.cable.section_mm2 == 4.0
    assert circuit.protection_device.tag == "-Q1"
    assert len(circuit.equipment) == 1
    assert circuit.equipment[0].tag == "-FC1"
