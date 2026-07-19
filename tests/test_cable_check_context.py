import pytest

from electrical_project_analyzer.review.cable_check_context import (
    CableCheckContext,
)


def test_cable_check_context_allows_unknown_values() -> None:
    context = CableCheckContext()

    assert context.installation_method is None
    assert context.cable_length_m is None
    assert context.can_calculate_voltage_drop() is False


def test_cable_check_context_stores_installation_data() -> None:
    context = CableCheckContext(
        installation_method="cable_tray",
        conductor_material="copper",
        insulation_material="xlpe",
        ambient_temperature_c=30.0,
        grouping_factor=1.0,
        loaded_conductors=3,
        cable_length_m=38.0,
    )

    assert context.installation_method == "cable_tray"
    assert context.conductor_material == "copper"
    assert context.insulation_material == "xlpe"
    assert context.ambient_temperature_c == 30.0
    assert context.grouping_factor == 1.0
    assert context.loaded_conductors == 3
    assert context.cable_length_m == 38.0
    assert context.can_calculate_voltage_drop() is True


def test_missing_ampacity_fields_returns_missing_field_names() -> None:
    context = CableCheckContext(
        conductor_material="copper",
        insulation_material="xlpe",
    )

    assert context.missing_ampacity_fields() == (
        "installation_method",
        "ambient_temperature_c",
        "grouping_factor",
        "loaded_conductors",
    )


@pytest.mark.parametrize(
    "grouping_factor",
    [
        0.0,
        -0.5,
        1.1,
    ],
)
def test_cable_check_context_rejects_invalid_grouping_factor(
    grouping_factor: float,
) -> None:
    with pytest.raises(ValueError):
        CableCheckContext(
            grouping_factor=grouping_factor,
        )


@pytest.mark.parametrize(
    ("field_name", "field_value"),
    [
        ("loaded_conductors", 0),
        ("loaded_conductors", -1),
        ("cable_length_m", 0.0),
        ("cable_length_m", -10.0),
        ("ambient_temperature_c", -273.15),
    ],
)
def test_cable_check_context_rejects_invalid_values(
    field_name: str,
    field_value: int | float,
) -> None:
    arguments = {
        field_name: field_value,
    }

    with pytest.raises(ValueError):
        CableCheckContext(**arguments)
