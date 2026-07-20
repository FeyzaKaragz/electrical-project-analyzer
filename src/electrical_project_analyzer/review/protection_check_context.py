from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ProtectionCheckContext:
    """Additional manufacturer and installation data for protection checks."""

    vfd_input_current_a: float | None = None
    vfd_recommended_protection_a: float | None = None
    installed_rcd_type: str | None = None
    required_rcd_type: str | None = None
    required_mcb_curve: str | None = None
    maintenance_switch_rated_current_a: float | None = None
    maintenance_switch_ac3_power_kw: float | None = None
    maintenance_switch_ac23_power_kw: float | None = None
    switching_under_load: bool | None = None
    vfd_motor_overload_protection_enabled: bool | None = None

    def __post_init__(self) -> None:
        numeric_values = {
            "vfd_input_current_a": self.vfd_input_current_a,
            "vfd_recommended_protection_a": (self.vfd_recommended_protection_a),
            "maintenance_switch_rated_current_a": (
                self.maintenance_switch_rated_current_a
            ),
            "maintenance_switch_ac3_power_kw": (self.maintenance_switch_ac3_power_kw),
            "maintenance_switch_ac23_power_kw": (self.maintenance_switch_ac23_power_kw),
        }

        for field_name, value in numeric_values.items():
            if value is not None and value <= 0:
                raise ValueError(f"{field_name} must be greater than zero.")

        text_values = {
            "installed_rcd_type": self.installed_rcd_type,
            "required_rcd_type": self.required_rcd_type,
            "required_mcb_curve": self.required_mcb_curve,
        }

        for field_name, value in text_values.items():
            if value is not None and not value.strip():
                raise ValueError(f"{field_name} cannot be blank.")

    def missing_vfd_upstream_fields(self) -> tuple[str, ...]:
        """Return missing values required for VFD upstream checks."""

        fields = {
            "vfd_input_current_a": self.vfd_input_current_a,
            "vfd_recommended_protection_a": (self.vfd_recommended_protection_a),
        }

        return tuple(
            field_name for field_name, value in fields.items() if value is None
        )

    def can_check_rcd_type(self) -> bool:
        """Return whether installed and required RCD types are available."""

        return (
            self.installed_rcd_type is not None and self.required_rcd_type is not None
        )

    def missing_maintenance_switch_fields(self) -> tuple[str, ...]:
        """Return missing data required for maintenance switch checks."""

        missing_fields: list[str] = []

        if self.maintenance_switch_rated_current_a is None:
            missing_fields.append("maintenance_switch_rated_current_a")

        if self.switching_under_load is None:
            missing_fields.append("switching_under_load")

        if self.maintenance_switch_ac3_power_kw is None:
            missing_fields.append("maintenance_switch_ac3_power_kw")

        if self.maintenance_switch_ac23_power_kw is None:
            missing_fields.append("maintenance_switch_ac23_power_kw")

        return tuple(missing_fields)
