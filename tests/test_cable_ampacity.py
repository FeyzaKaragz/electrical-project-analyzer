from pathlib import Path

import pytest

from electrical_project_analyzer.calculations.cable_ampacity import (
    CableAmpacityTable,
    calculate_adjusted_ampacity,
    find_matching_ampacity_table,
    load_cable_ampacity_tables,
)


def make_table(
    verification_status: str = "verified",
) -> CableAmpacityTable:
    return CableAmpacityTable(
        table_id="TEST-CU-XLPE-TRAY-3",
        verification_status=verification_status,
        source_reference="Approved test reference",
        installation_method="cable_tray",
        conductor_material="copper",
        insulation_material="xlpe_90c",
        loaded_conductors=3,
        reference_ambient_temperature_c=30.0,
        ambient_temperature_factors={
            30.0: 1.0,
            40.0: 0.91,
        },
        ampacity_by_section_mm2={
            2.5: 30.0,
            4.0: 40.0,
        },
    )


def test_loads_development_ampacity_table() -> None:
    project_root = Path(__file__).resolve().parents[1]
    path = project_root / "data" / "engineering" / "cable_ampacity_table.json"

    tables = load_cable_ampacity_tables(path)

    assert len(tables) == 1
    assert tables[0].table_id == "DEV-CU-XLPE-TRAY-3"
    assert tables[0].verification_status == "development"
    assert tables[0].get_base_ampacity(4.0) == 40.0


def test_finds_matching_ampacity_table() -> None:
    table = make_table()

    result = find_matching_ampacity_table(
        tables=[table],
        installation_method="CABLE_TRAY",
        conductor_material="Copper",
        insulation_material="XLPE_90C",
        loaded_conductors=3,
    )

    assert result is table


def test_returns_none_when_no_ampacity_table_matches() -> None:
    result = find_matching_ampacity_table(
        tables=[make_table()],
        installation_method="conduit",
        conductor_material="copper",
        insulation_material="xlpe_90c",
        loaded_conductors=3,
    )

    assert result is None


def test_calculates_adjusted_ampacity() -> None:
    calculation = calculate_adjusted_ampacity(
        table=make_table(),
        section_mm2=4.0,
        ambient_temperature_c=40.0,
        grouping_factor=0.8,
    )

    assert calculation.base_ampacity_a == 40.0
    assert calculation.ambient_temperature_factor == 0.91
    assert calculation.grouping_factor == 0.8
    assert calculation.adjusted_ampacity_a == pytest.approx(29.12)


def test_adjusted_ampacity_rejects_unknown_section() -> None:
    with pytest.raises(
        ValueError,
        match="is not in table",
    ):
        calculate_adjusted_ampacity(
            table=make_table(),
            section_mm2=6.0,
            ambient_temperature_c=30.0,
            grouping_factor=1.0,
        )


def test_adjusted_ampacity_rejects_unknown_temperature() -> None:
    with pytest.raises(
        ValueError,
        match="is not in table",
    ):
        calculate_adjusted_ampacity(
            table=make_table(),
            section_mm2=4.0,
            ambient_temperature_c=35.0,
            grouping_factor=1.0,
        )
