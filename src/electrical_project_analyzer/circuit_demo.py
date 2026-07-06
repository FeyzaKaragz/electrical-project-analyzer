from electrical_project_analyzer.calculations.current import (
    calculate_current,
)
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


def main() -> None:
    motor = Load(
        tag="-M1",
        description="Circulation Pump",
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

    cable = Cable(
        tag="-W1",
        cores=4,
        section_mm2=4.0,
        material=ConductorMaterial.COPPER,
        insulation=CableInsulation.XLPE,
        length_m=38.0,
        cable_type="N2XH-J",
    )

    circuit = Circuit(
        circuit_id="CIR-001",
        description="Circulation Pump Feeder",
        load=motor,
        cable=cable,
        protection_device=breaker,
    )

    circuit.add_equipment(vfd)

    current = calculate_current(circuit.load)

    print()
    print("CIRCUIT ANALYSIS")
    print("=" * 40)

    print(f"Circuit:       {circuit.circuit_id}")
    print(f"Description:   {circuit.description}")

    print()
    print("LOAD")
    print("-" * 40)
    print(f"Tag:           {circuit.load.tag}")
    print(f"Power:         {circuit.load.power_kw} kW")
    print(f"Current:       {current} A")

    print()
    print("PROTECTION")
    print("-" * 40)

    if circuit.protection_device is not None:
        print(f"Tag:           {circuit.protection_device.tag}")
        print(f"Manufacturer:  {circuit.protection_device.manufacturer}")
        print(f"Model:         {circuit.protection_device.model}")

    print()
    print("CABLE")
    print("-" * 40)

    if circuit.cable is not None:
        print(f"Tag:           {circuit.cable.tag}")
        print(f"Section:       {circuit.cable.section_mm2} mm²")
        print(f"Length:        {circuit.cable.length_m} m")

    print()
    print("ADDITIONAL EQUIPMENT")
    print("-" * 40)

    for equipment in circuit.equipment:
        print(f"{equipment.tag}: {equipment.manufacturer} {equipment.model}")


if __name__ == "__main__":
    main()
