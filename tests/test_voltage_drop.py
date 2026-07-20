import pytest

from electrical_project_analyzer.calculations.voltage_drop import (
    calculate_three_phase_resistive_voltage_drop,
)


def test_calculates_three_phase_resistive_voltage_drop() -> None:
    result = calculate_three_phase_resistive_voltage_drop(
        current_a=13.55,
        voltage_v=400.0,
        cable_length_m=38.0,
        cable_section_mm2=4.0,
        conductor_material="copper",
    )

    assert result.conductor_resistance_ohm == pytest.approx(0.16625)
    assert result.voltage_drop_v == pytest.approx(
        3.902,
        rel=1e-3,
    )
    assert result.voltage_drop_percent == pytest.approx(
        0.975,
        rel=1e-3,
    )


def test_voltage_drop_accepts_case_insensitive_material() -> None:
    result = calculate_three_phase_resistive_voltage_drop(
        current_a=10.0,
        voltage_v=400.0,
        cable_length_m=20.0,
        cable_section_mm2=2.5,
        conductor_material="Copper",
    )

    assert result.voltage_drop_percent > 0


def test_voltage_drop_rejects_unsupported_material() -> None:
    with pytest.raises(
        ValueError,
        match="Unsupported conductor material",
    ):
        calculate_three_phase_resistive_voltage_drop(
            current_a=10.0,
            voltage_v=400.0,
            cable_length_m=20.0,
            cable_section_mm2=2.5,
            conductor_material="steel",
        )


@pytest.mark.parametrize(
    ("field_name", "field_value"),
    [
        ("current_a", 0.0),
        ("voltage_v", 0.0),
        ("cable_length_m", 0.0),
        ("cable_section_mm2", 0.0),
    ],
)
def test_voltage_drop_rejects_non_positive_values(
    field_name: str,
    field_value: float,
) -> None:
    arguments: dict[str, float | str] = {
        "current_a": 10.0,
        "voltage_v": 400.0,
        "cable_length_m": 20.0,
        "cable_section_mm2": 2.5,
        "conductor_material": "copper",
    }
    arguments[field_name] = field_value

    with pytest.raises(ValueError):
        calculate_three_phase_resistive_voltage_drop(**arguments)
