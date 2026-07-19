from electrical_project_analyzer.review.check_severity import CheckSeverity


def test_check_severity_values() -> None:
    assert CheckSeverity.PASS == "PASS"
    assert CheckSeverity.WARNING == "WARNING"
    assert CheckSeverity.ERROR == "ERROR"
    assert CheckSeverity.REVIEW == "REVIEW"


def test_check_severity_can_be_created_from_string() -> None:
    severity = CheckSeverity("WARNING")

    assert severity is CheckSeverity.WARNING
