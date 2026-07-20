import pytest

from electrical_project_analyzer.review.protection_check_context import (
    ProtectionCheckContext,
)


def test_protection_context_allows_unknown_values() -> None:
    context = ProtectionCheckContext()

    assert context.vfd_input_current_a is None
    assert context.required_rcd_type is None
    assert context.switching_under_load is None
    assert context.can_check_rcd_type() is False


def test_protection_context_stores_values() -> None:
    context = ProtectionCheckContext(
        vfd_input_current_a=12.0,
        vfd_recommended_protection_a=25.0,
        installed_rcd_type="B",
        required_rcd_type="B",
        required_mcb_curve="C",
        maintenance_switch_rated_current_a=25.0,
        maintenance_switch_ac3_power_kw=5.5,
        maintenance_switch_ac23_power_kw=7.5,
        switching_under_load=False,
        vfd_motor_overload_protection_enabled=True,
    )

    assert context.vfd_input_current_a == 12.0
    assert context.vfd_recommended_protection_a == 25.0
    assert context.installed_rcd_type == "B"
    assert context.required_rcd_type == "B"
    assert context.required_mcb_curve == "C"
    assert context.maintenance_switch_rated_current_a == 25.0
    assert context.maintenance_switch_ac3_power_kw == 5.5
    assert context.maintenance_switch_ac23_power_kw == 7.5
    assert context.switching_under_load is False
    assert context.vfd_motor_overload_protection_enabled is True
    assert context.can_check_rcd_type() is True


def test_missing_vfd_upstream_fields_returns_missing_names() -> None:
    context = ProtectionCheckContext(
        vfd_input_current_a=12.0,
    )

    assert context.missing_vfd_upstream_fields() == ("vfd_recommended_protection_a",)


def test_missing_maintenance_switch_fields() -> None:
    context = ProtectionCheckContext(
        maintenance_switch_rated_current_a=25.0,
        switching_under_load=False,
    )

    assert context.missing_maintenance_switch_fields() == (
        "maintenance_switch_ac3_power_kw",
        "maintenance_switch_ac23_power_kw",
    )


@pytest.mark.parametrize(
    "field_name",
    [
        "vfd_input_current_a",
        "vfd_recommended_protection_a",
        "maintenance_switch_rated_current_a",
        "maintenance_switch_ac3_power_kw",
        "maintenance_switch_ac23_power_kw",
    ],
)
def test_protection_context_rejects_non_positive_values(
    field_name: str,
) -> None:
    arguments = {
        field_name: 0.0,
    }

    with pytest.raises(
        ValueError,
        match="must be greater than zero",
    ):
        ProtectionCheckContext(**arguments)


@pytest.mark.parametrize(
    "field_name",
    [
        "installed_rcd_type",
        "required_rcd_type",
        "required_mcb_curve",
    ],
)
def test_protection_context_rejects_blank_text(
    field_name: str,
) -> None:
    arguments = {
        field_name: "   ",
    }

    with pytest.raises(
        ValueError,
        match="cannot be blank",
    ):
        ProtectionCheckContext(**arguments)
