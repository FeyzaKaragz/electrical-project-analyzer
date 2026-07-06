import pytest

from electrical_project_analyzer.calculations.current import (
    calculate_current,
)
from electrical_project_analyzer.domain.load import (
    Load,
    SupplyType,
)


def test_three_phase_motor_current() -> None:
    load = Load(
        tag="-M1",
        description="Main circulation pump",
        power_kw=7.5,
        voltage_v=400,
        supply_type=SupplyType.AC_THREE_PHASE,
        power_factor=0.82,
        efficiency=0.90,
    )

    current = calculate_current(load)

    assert current == pytest.approx(
        14.67,
        rel=0.01,
    )


def test_zero_power_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Power must be greater than zero",
    ):
        Load(
            tag="-M1",
            description="Invalid motor",
            power_kw=0,
            voltage_v=400,
            supply_type=SupplyType.AC_THREE_PHASE,
        )


def test_invalid_power_factor_is_rejected() -> None:
    with pytest.raises(
        ValueError,
        match="Power factor must be between 0 and 1",
    ):
        Load(
            tag="-M1",
            description="Invalid motor",
            power_kw=7.5,
            voltage_v=400,
            supply_type=SupplyType.AC_THREE_PHASE,
            power_factor=1.2,
        )
