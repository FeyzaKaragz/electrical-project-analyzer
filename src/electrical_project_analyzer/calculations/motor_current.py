from math import sqrt

DEFAULT_MOTOR_POWER_FACTOR = 0.85
DEFAULT_MOTOR_EFFICIENCY = 0.90


def calculate_three_phase_motor_current(
    power_kw: float,
    voltage_v: float,
    power_factor: float = DEFAULT_MOTOR_POWER_FACTOR,
    efficiency: float = DEFAULT_MOTOR_EFFICIENCY,
) -> float:
    """Calculate the approximate current of a three-phase motor."""

    if power_kw <= 0:
        raise ValueError("Motor power must be greater than zero.")

    if voltage_v <= 0:
        raise ValueError("Motor voltage must be greater than zero.")

    if not 0 < power_factor <= 1:
        raise ValueError(
            "Motor power factor must be greater than zero and at most one."
        )

    if not 0 < efficiency <= 1:
        raise ValueError("Motor efficiency must be greater than zero and at most one.")

    power_w = power_kw * 1000

    return power_w / (sqrt(3) * voltage_v * power_factor * efficiency)
