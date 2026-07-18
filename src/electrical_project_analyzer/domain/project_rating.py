from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectRating:
    project_name: str | None = None
    project_id: str | None = None
    total_power_kw: float | None = None
    rated_current_a: float | None = None
    rated_voltage_v: float | None = None
    control_voltage_v: float | None = None
    frequency_hz: float | None = None
    earthing_type: str | None = None
    ip_rating: str | None = None

    def __post_init__(self) -> None:
        _validate_positive_optional(
            self.total_power_kw,
            "Total power",
        )
        _validate_positive_optional(
            self.rated_current_a,
            "Rated current",
        )
        _validate_positive_optional(
            self.rated_voltage_v,
            "Rated voltage",
        )
        _validate_positive_optional(
            self.control_voltage_v,
            "Control voltage",
        )
        _validate_positive_optional(
            self.frequency_hz,
            "Frequency",
        )


def _validate_positive_optional(
    value: float | None,
    field_name: str,
) -> None:
    if value is not None and value <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
