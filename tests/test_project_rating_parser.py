from electrical_project_analyzer.drawing.drawing_text import (
    DrawingText,
)
from electrical_project_analyzer.drawing.project_rating_parser import (
    parse_project_rating,
)


def test_parse_project_rating() -> None:
    text = (
        "Project Name ODS & HEX PUMP CONTROL PANEL "
        "Project Model ODS & HEX PUMP CONTROL PANEL "
        "Project ID MAT-OPR-0626-CP0001-01 "
        "Total Power 12.5kW "
        "Rated Voltage 3~400V AC "
        "Rated Current 22A "
        "Frequency 50 Hz "
        "Rated Control Voltage 24V DC "
        "Type of Earthing TT/TN-S "
        "IP Rate IP54"
    )

    drawing_text = DrawingText(
        text=text,
        page_number=1,
        x0=0,
        y0=0,
        x1=100,
        y1=20,
    )

    rating = parse_project_rating([drawing_text])

    assert rating.project_name == ("ODS & HEX PUMP CONTROL PANEL")
    assert rating.project_id == ("MAT-OPR-0626-CP0001-01")
    assert rating.total_power_kw == 12.5
    assert rating.rated_current_a == 22.0
    assert rating.rated_voltage_v == 400.0
    assert rating.control_voltage_v == 24.0
    assert rating.frequency_hz == 50.0
    assert rating.earthing_type == "TT/TN-S"
    assert rating.ip_rating == "IP54"
