from electrical_project_analyzer.calculations.power import (
    calculate_apparent_power_kva,
    calculate_demand_power_kw,
    calculate_input_power_kw,
    calculate_reactive_power_kvar,
)
from electrical_project_analyzer.domain.load_summary import (
    LoadSummary,
)
from electrical_project_analyzer.domain.project import (
    Project,
)


def calculate_project_load_summary(
    project: Project,
) -> LoadSummary:
    """Calculate total electrical project load summary."""

    installed_power = 0.0
    input_power = 0.0
    demand_power = 0.0
    apparent_power = 0.0
    reactive_power = 0.0

    for circuit in project.circuits:
        load = circuit.load

        installed_power += load.power_kw

        input_power += calculate_input_power_kw(load)

        demand_power += calculate_demand_power_kw(load)

        apparent_power += calculate_apparent_power_kva(load)

        reactive_power += calculate_reactive_power_kvar(load)

    return LoadSummary(
        total_installed_power_kw=round(
            installed_power,
            3,
        ),
        total_input_power_kw=round(
            input_power,
            3,
        ),
        total_demand_power_kw=round(
            demand_power,
            3,
        ),
        total_apparent_power_kva=round(
            apparent_power,
            3,
        ),
        total_reactive_power_kvar=round(
            reactive_power,
            3,
        ),
        circuit_count=len(project.circuits),
    )
