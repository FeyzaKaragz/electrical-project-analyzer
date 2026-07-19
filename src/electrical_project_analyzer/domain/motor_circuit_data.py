from dataclasses import dataclass


@dataclass(frozen=True)
class MotorCircuitData:
    page_number: int
    circuit_name: str | None = None

    motor_tag: str | None = None
    motor_power_kw: float | None = None
    motor_current_a: float | None = None
    motor_voltage_v: float | None = None

    motor_cable_tag: str | None = None
    motor_cable_cores: int | None = None
    motor_cable_section_mm2: float | None = None
    motor_cable_type: str | None = None

    mcb_tag: str | None = None
    mcb_current_a: float | None = None
    mcb_curve: str | None = None
    mcb_model: str | None = None

    elcb_tag: str | None = None
    elcb_current_a: float | None = None
    elcb_residual_current_ma: float | None = None
    elcb_model: str | None = None

    vfd_tag: str | None = None
    vfd_power_kw: float | None = None
    vfd_current_a: float | None = None
    vfd_model: str | None = None

    def __post_init__(self) -> None:
        if self.page_number <= 0:
            raise ValueError("Page number must be greater than zero.")

        _validate_positive_optional(
            self.motor_power_kw,
            "Motor power",
        )
        _validate_positive_optional(
            self.motor_current_a,
            "Motor current",
        )
        _validate_positive_optional(
            self.motor_voltage_v,
            "Motor voltage",
        )
        _validate_positive_optional(
            self.motor_cable_section_mm2,
            "Motor cable section",
        )
        _validate_positive_optional(
            self.mcb_current_a,
            "MCB current",
        )
        _validate_positive_optional(
            self.elcb_current_a,
            "ELCB current",
        )
        _validate_positive_optional(
            self.elcb_residual_current_ma,
            "ELCB residual current",
        )
        _validate_positive_optional(
            self.vfd_power_kw,
            "VFD power",
        )
        _validate_positive_optional(
            self.vfd_current_a,
            "VFD current",
        )


def _validate_positive_optional(
    value: float | None,
    field_name: str,
) -> None:
    if value is not None and value <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
