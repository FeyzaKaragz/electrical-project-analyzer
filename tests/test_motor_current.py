import pytest

from electrical_project_analyzer.calculations.motor_current import (
    DEFAULT_MOTOR_EFFICIENCY,
    DEFAULT_MOTOR_POWER_FACTOR,
    calculate_three_phase_motor_current,
)


def test_calculate_three_phase_motor_current_with_defaults() -> None:
    current_a = calculate_three_phase_motor_current(
        power_kw=4.0,
        voltage_v=400.0,
    )

    assert current_a == pytest.approx(7.547, rel=1e-3)


def test_calculate_three_phase_motor_current_with_custom_values() -> None:
    current_a = calculate_three_phase_motor_current(
        power_kw=7.5,
        voltage_v=400.0,
        power_factor=0.90,
        efficiency=0.92,
    )

    assert current_a == pytest.approx(13.073, rel=1e-3)


def test_default_motor_assumptions() -> None:
    assert DEFAULT_MOTOR_POWER_FACTOR == 0.85
    assert DEFAULT_MOTOR_EFFICIENCY == 0.90


@pytest.mark.parametrize(
    ("power_kw", "voltage_v"),
    [
        (0.0, 400.0),
        (-1.0, 400.0),
        (4.0, 0.0),
        (4.0, -400.0),
    ],
)
def test_motor_current_rejects_invalid_power_or_voltage(
    power_kw: float,
    voltage_v: float,
) -> None:
    with pytest.raises(ValueError):
        calculate_three_phase_motor_current(
            power_kw=power_kw,
            voltage_v=voltage_v,
        )


@pytest.mark.parametrize(
    "power_factor",
    [
        0.0,
        -0.10,
        1.10,
    ],
)
def test_motor_current_rejects_invalid_power_factor(
    power_factor: float,
) -> None:
    with pytest.raises(ValueError):
        calculate_three_phase_motor_current(
            power_kw=4.0,
            voltage_v=400.0,
            power_factor=power_factor,
        )


@pytest.mark.parametrize(
    "efficiency",
    [
        0.0,
        -0.10,
        1.10,
    ],
)
def test_motor_current_rejects_invalid_efficiency(
    efficiency: float,
) -> None:
    with pytest.raises(ValueError):
        calculate_three_phase_motor_current(
            power_kw=4.0,
            voltage_v=400.0,
            efficiency=efficiency,
        )
