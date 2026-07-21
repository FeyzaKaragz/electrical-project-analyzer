from PySide6.QtCore import Qt

from electrical_project_analyzer.application.analysis_service import (
    DemoProjectAnalysisService,
)
from electrical_project_analyzer.application.excel_analysis_exporter import (
    ExcelAnalysisExporter,
)
from electrical_project_analyzer.ui.main_window import (
    MainWindow,
)


def create_window() -> MainWindow:
    return MainWindow(
        analysis_service=DemoProjectAnalysisService(),
        exporter=ExcelAnalysisExporter(),
        ai_service=None,
    )


def test_main_window_starts_with_disabled_actions(
    qtbot,
) -> None:
    window = create_window()
    qtbot.addWidget(window)

    assert window.analyze_button.isEnabled() is False
    assert window.export_button.isEnabled() is False
    assert window.ai_review_button.isEnabled() is False


def test_selecting_pdf_enables_analyze_button(
    qtbot,
    tmp_path,
) -> None:
    window = create_window()
    qtbot.addWidget(window)

    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_bytes(b"%PDF-1.4")

    window.set_selected_pdf_path(pdf_path)

    assert window.analyze_button.isEnabled() is True
    assert window.pdf_path_edit.text() == str(pdf_path)


def test_analysis_populates_application_tabs(
    qtbot,
    tmp_path,
) -> None:
    window = create_window()
    qtbot.addWidget(window)
    window.show()

    pdf_path = tmp_path / "test.pdf"
    pdf_path.write_bytes(b"%PDF-1.4")

    window.set_selected_pdf_path(pdf_path)

    qtbot.mouseClick(
        window.analyze_button,
        Qt.MouseButton.LeftButton,
    )

    qtbot.waitUntil(
        lambda: window.last_result is not None,
        timeout=3000,
    )

    qtbot.waitUntil(
        lambda: window.analysis_thread is None,
        timeout=3000,
    )

    assert window.bom_widget.model.rowCount() == 3
    assert window.motor_circuits_widget.model.rowCount() == 2
    assert window.findings_widget.model.rowCount() == 2
    assert window.export_button.isEnabled() is True
    assert window.progress_bar.value() == 100
    assert window.status_label.text() == ("Analysis completed.")
