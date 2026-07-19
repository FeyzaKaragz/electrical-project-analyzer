from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CableCheckContext:
    """Installation data required for deterministic cable checks."""

    installation_method: str | None = None
    conductor_material: str | None = None
    insulation_material: str | None = None
    ambient_temperature_c: float | None = None
    grouping_factor: float | None = None
    loaded_conductors: int | None = None
    cable_length_m: float | None = None

    def __post_init__(self) -> None:
        if (
            self.ambient_temperature_c is not None
            and self.ambient_temperature_c <= -273.15
        ):
            raise ValueError("Ambient temperature must be above absolute zero.")

        if self.grouping_factor is not None:
            if not 0 < self.grouping_factor <= 1:
                raise ValueError(
                    "Grouping factor must be greater than zero and at most one."
                )

        if self.loaded_conductors is not None and self.loaded_conductors <= 0:
            raise ValueError("Loaded conductor count must be greater than zero.")

        if self.cable_length_m is not None and self.cable_length_m <= 0:
            raise ValueError("Cable length must be greater than zero.")

    def missing_ampacity_fields(self) -> tuple[str, ...]:
        """Return missing fields required for an ampacity lookup."""

        required_fields = {
            "installation_method": self.installation_method,
            "conductor_material": self.conductor_material,
            "insulation_material": self.insulation_material,
            "ambient_temperature_c": self.ambient_temperature_c,
            "grouping_factor": self.grouping_factor,
            "loaded_conductors": self.loaded_conductors,
        }

        return tuple(
            field_name
            for field_name, field_value in required_fields.items()
            if field_value is None
        )

    def can_calculate_voltage_drop(self) -> bool:
        """Return whether cable length is available."""

        return self.cable_length_m is not None
