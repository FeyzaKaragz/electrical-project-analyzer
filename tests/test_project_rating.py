import pytest

from electrical_project_analyzer.domain.project_rating import (
    ProjectRating,
)


def test_create_project_rating() -> None:
    rating = ProjectRating(
        project_name="ODS & HEX PUMP CONTROL PANEL",
        project_id="MAT-OPR-0626-CP0001-01",
        total_power_kw=12.5,
        rated_current_a=22.0,
        rated_voltage_v=400.0,
        control_voltage_v=24.0,
        frequency_hz=50.0,
        earthing_type="TT/TN-S",
        ip_rating="IP54",
    )

    assert rating.total_power_kw == 12.5
    assert rating.rated_current_a == 22.0
    assert rating.rated_voltage_v == 400.0


def test_reject_negative_rated_current() -> None:
    with pytest.raises(
        ValueError,
        match="Rated current must be greater than zero",
    ):
        ProjectRating(
            rated_current_a=-10.0,
        )
