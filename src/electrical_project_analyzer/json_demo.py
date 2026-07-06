from pathlib import Path

from electrical_project_analyzer.calculations.project_summary import (
    calculate_project_load_summary,
)
from electrical_project_analyzer.io.project_loader import (
    load_project_from_json,
)


def main() -> None:
    project_file = Path("data/sample_project.json")

    project = load_project_from_json(project_file)

    summary = calculate_project_load_summary(project)

    print()
    print("PROJECT LOAD SUMMARY")
    print("=" * 40)

    print(f"Project: {project.name}")

    print(f"Circuits: {summary.circuit_count}")

    print(f"Installed Power: {summary.total_installed_power_kw} kW")

    print(f"Input Power: {summary.total_input_power_kw} kW")

    print(f"Demand Power: {summary.total_demand_power_kw} kW")

    print(f"Apparent Power: {summary.total_apparent_power_kva} kVA")

    print(f"Reactive Power: {summary.total_reactive_power_kvar} kvar")


if __name__ == "__main__":
    main()
