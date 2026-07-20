import pytest

from electrical_project_analyzer.review.check_severity import (
    CheckSeverity,
)
from electrical_project_analyzer.review.protective_conductor_checks import (
    ProtectiveConductorInput,
    calculate_simplified_minimum_pe_section,
    check_protective_conductor_section,
)


@pytest.mark.parametrize(
    (
        "phase_section_mm2",
        "expected_pe_section_mm2",
    ),
    [
        (4.0, 4.0),
        (16.0, 16.0),
        (25.0, 16.0),
        (35.0, 16.0),
        (50.0, 25.0),
        (95.0, 50.0),
    ],
)
def test_calculates_simplified_minimum_pe_section(
    phase_section_mm2: float,
    expected_pe_section_mm2: float,
) -> None:
    result = calculate_simplified_minimum_pe_section(phase_section_mm2)

    assert result == expected_pe_section_mm2


def test_pe_check_returns_pass() -> None:
    data = ProtectiveConductorInput(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        phase_section_mm2=4.0,
        pe_section_mm2=4.0,
        same_material=True,
        same_cable_or_enclosure=True,
    )

    result = check_protective_conductor_section(data)

    assert result.rule_code == "CABLE_PE_001"
    assert result.severity is CheckSeverity.PASS
    assert result.actual_value == "4 mm2"


def test_pe_check_returns_error_for_undersized_pe() -> None:
    data = ProtectiveConductorInput(
        page_number=7,
        circuit_name="Large Motor",
        phase_section_mm2=50.0,
        pe_section_mm2=16.0,
        same_material=True,
        same_cable_or_enclosure=True,
    )

    result = check_protective_conductor_section(data)

    assert result.severity is CheckSeverity.ERROR
    assert result.expected_value == ">= 25 mm2"


def test_pe_check_returns_review_when_section_is_missing() -> None:
    data = ProtectiveConductorInput(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        phase_section_mm2=4.0,
        pe_section_mm2=None,
        same_material=True,
        same_cable_or_enclosure=True,
    )

    result = check_protective_conductor_section(data)

    assert result.severity is CheckSeverity.REVIEW


def test_pe_check_returns_review_for_different_material() -> None:
    data = ProtectiveConductorInput(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        phase_section_mm2=4.0,
        pe_section_mm2=4.0,
        same_material=False,
        same_cable_or_enclosure=True,
    )

    result = check_protective_conductor_section(data)

    assert result.severity is CheckSeverity.REVIEW


def test_pe_check_returns_review_for_separate_conductor() -> None:
    data = ProtectiveConductorInput(
        page_number=3,
        circuit_name="ODS-1000 Pump",
        phase_section_mm2=4.0,
        pe_section_mm2=4.0,
        same_material=True,
        same_cable_or_enclosure=False,
    )

    result = check_protective_conductor_section(data)

    assert result.severity is CheckSeverity.REVIEW
