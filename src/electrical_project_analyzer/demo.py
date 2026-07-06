from electrical_project_analyzer.calculations.current import (
    calculate_current,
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

    current = calculate_current(motor)

    print("ELECTRICAL LOAD ANALYSIS")
    print("-" * 30)
    print(f"Tag:          {motor.tag}")
    print(f"Description:  {motor.description}")
    print(f"Power:        {motor.power_kw} kW")
    print(f"Voltage:      {motor.voltage_v} V")
    print(f"Current:      {current} A")


if __name__ == "__main__":
    main()
