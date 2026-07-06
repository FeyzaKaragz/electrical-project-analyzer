import pytest

from electrical_project_analyzer.calculations.power import (
    calculate_active_power_kw,
    calculate_apparent_power_kva,
    calculate_input_power_kw,
    calculate_reactive_power_kvar,
)
from electrical_project_analyzer.domain.load import (
    Load,
    SupplyType,
)


@pytest.fixture
def motor_load() -> Load:
    return Load(
        tag="-M1",
        description="Circulation Pump",
        power_kw=7.5,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.82,
        efficiency=0.90,
    )


def test_active_power(
    motor_load: Load,
) -> None:
    result = calculate_active_power_kw(motor_load)

    assert result == 7.5


def test_input_power(
    motor_load: Load,
) -> None:
    result = calculate_input_power_kw(motor_load)

    assert result == pytest.approx(
        8.333,
        rel=0.01,
    )


def test_apparent_power(
    motor_load: Load,
) -> None:
    result = calculate_apparent_power_kva(motor_load)

    assert result == pytest.approx(
        10.16,
        rel=0.01,
    )


def test_reactive_power(
    motor_load: Load,
) -> None:
    result = calculate_reactive_power_kvar(motor_load)

    assert result > 0


def test_demand_power() -> None:
    load = Load(
        tag="-M2",
        description="Secondary Pump",
        power_kw=4.0,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.84,
        efficiency=0.88,
        demand_factor=0.75,
    )

    from electrical_project_analyzer.calculations.power import (
        calculate_demand_power_kw,
    )

    result = calculate_demand_power_kw(load)

    assert result > 0
