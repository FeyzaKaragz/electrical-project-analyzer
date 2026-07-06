from pathlib import Path

from electrical_project_analyzer.bom.aggregator import (
    create_bom,
)
from electrical_project_analyzer.bom.project_equipment import (
    collect_project_equipment,
)
from electrical_project_analyzer.io.project_loader import (
    load_project_from_json,
)


def main() -> None:
    project_file = Path("data/sample_project.json")

    project = load_project_from_json(project_file)

    equipment_list = collect_project_equipment(project)

    bom = create_bom(equipment_list)

    print()
    print("BILL OF MATERIALS")
    print("=" * 70)

    print(f"{'Manufacturer':<15}{'Model':<25}{'Category':<20}{'Qty':>5}")

    print("-" * 70)

    for item in bom:
        print(
            f"{item.manufacturer:<15}"
            f"{item.model:<25}"
            f"{item.category.value:<20}"
            f"{item.quantity:>5}"
        )


if __name__ == "__main__":
    main()
