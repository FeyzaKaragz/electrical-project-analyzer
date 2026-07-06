from electrical_project_analyzer.calculations.project_summary import (
    calculate_project_load_summary,
)
from electrical_project_analyzer.domain.circuit import (
    Circuit,
)
from electrical_project_analyzer.domain.load import (
    Load,
    SupplyType,
)
from electrical_project_analyzer.domain.project import (
    Project,
)


def main() -> None:
    project = Project(name="Filtration System Panel")

    pump_1 = Load(
        tag="-M1",
        description="Main Circulation Pump",
        power_kw=7.5,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.82,
        efficiency=0.90,
        demand_factor=1.0,
    )

    pump_2 = Load(
        tag="-M2",
        description="Secondary Pump",
        power_kw=4.0,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.84,
        efficiency=0.88,
        demand_factor=0.8,
    )

    fan = Load(
        tag="-M3",
        description="Cooling Fan",
        power_kw=1.5,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.80,
        efficiency=0.85,
        demand_factor=1.0,
    )

    heater = Load(
        tag="-H1",
        description="Panel Heater",
        power_kw=1.0,
        voltage_v=230,
        supply_type=SupplyType.AC_SINGLE_PHASE,
        power_factor=1.0,
        efficiency=1.0,
        demand_factor=0.5,
    )

    project.add_circuit(
        Circuit(
            circuit_id="CIR-001",
            description="Main Pump Feeder",
            load=pump_1,
        )
    )

    project.add_circuit(
        Circuit(
            circuit_id="CIR-002",
            description="Secondary Pump Feeder",
            load=pump_2,
        )
    )

    project.add_circuit(
        Circuit(
            circuit_id="CIR-003",
            description="Fan Feeder",
            load=fan,
        )
    )

    project.add_circuit(
        Circuit(
            circuit_id="CIR-004",
            description="Panel Heater",
            load=heater,
        )
    )

    summary = calculate_project_load_summary(project)

    print()
    print("PROJECT LOAD SUMMARY")
    print("=" * 40)

    print(f"Project:              {project.name}")
    print(f"Circuits:             {summary.circuit_count}")
    print(f"Installed Power:      {summary.total_installed_power_kw} kW")
    print(f"Input Power:          {summary.total_input_power_kw} kW")
    print(f"Demand Power:         {summary.total_demand_power_kw} kW")
    print(f"Apparent Power:       {summary.total_apparent_power_kva} kVA")
    print(f"Reactive Power:       {summary.total_reactive_power_kvar} kvar")


if __name__ == "__main__":
    main()
