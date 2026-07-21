from PySide6.QtCore import Qt

from electrical_project_analyzer.application.analysis_result import (
    BomViewRow,
    MotorCircuitViewRow,
)
from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.review.check_severity import (
    CheckSeverity,
)
from electrical_project_analyzer.ui.models.bom_table_model import (
    BomTableModel,
)
from electrical_project_analyzer.ui.models.finding_table_model import (
    FindingTableModel,
)
from electrical_project_analyzer.ui.models.motor_circuit_table_model import (
    MotorCircuitTableModel,
)


def test_bom_table_model_displays_rows() -> None:
    model = BomTableModel(
        rows=(
            BomViewRow(
                category="MCB",
                manufacturer="ABB",
                model="S203-C25",
                description="Circuit breaker",
                quantity=2,
            ),
        )
    )

    assert model.rowCount() == 1
    assert model.columnCount() == 7

    model_index = model.index(
        0,
        2,
    )

    assert (
        model.data(
            model_index,
            Qt.ItemDataRole.DisplayRole,
        )
        == "S203-C25"
    )


def test_motor_circuit_table_model_displays_rows() -> None:
    model = MotorCircuitTableModel(
        rows=(
            MotorCircuitViewRow(
                page_number=3,
                circuit_name="Pump",
                motor_tag="-3M1",
                motor_power_kw=4.0,
                motor_current_a=7.23,
                motor_voltage_v=400.0,
                vfd_model="VFD",
                vfd_power_kw=5.5,
                vfd_current_a=13.0,
                mcb_model="MCB",
                mcb_current_a=25.0,
                elcb_model="ELCB",
                elcb_current_a=25.0,
                cable_tag="-3W1",
                cable_type="Cable",
                cable_section_mm2=4.0,
            ),
        )
    )

    assert model.rowCount() == 1
    assert model.columnCount() == 16

    model_index = model.index(
        0,
        2,
    )

    assert (
        model.data(
            model_index,
            Qt.ItemDataRole.DisplayRole,
        )
        == "-3M1"
    )


def test_finding_table_defaults_to_actionable() -> None:
    rows = (
        EngineeringFinding(
            rule_code="ERROR_RULE",
            severity=CheckSeverity.ERROR,
            message="Error.",
        ),
        EngineeringFinding(
            rule_code="PASS_RULE",
            severity=CheckSeverity.PASS,
            message="Pass.",
        ),
    )

    model = FindingTableModel(rows)

    assert model.filter_value == "ACTIONABLE"
    assert model.rowCount() == 1


def test_finding_table_can_show_pass_rows() -> None:
    rows = (
        EngineeringFinding(
            rule_code="ERROR_RULE",
            severity=CheckSeverity.ERROR,
            message="Error.",
        ),
        EngineeringFinding(
            rule_code="PASS_RULE",
            severity=CheckSeverity.PASS,
            message="Pass.",
        ),
    )

    model = FindingTableModel(rows)

    model.set_filter("PASS")

    assert model.rowCount() == 1

    model_index = model.index(
        0,
        1,
    )

    assert (
        model.data(
            model_index,
            Qt.ItemDataRole.DisplayRole,
        )
        == "PASS_RULE"
    )
