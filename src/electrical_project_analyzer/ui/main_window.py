from pathlib import Path

from PySide6.QtCore import (
    QThread,
    Slot,
)
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from electrical_project_analyzer.ai.review_input import (
    AiEngineeringReviewInput,
)
from electrical_project_analyzer.ai.review_output import (
    AiEngineeringReview,
)
from electrical_project_analyzer.ai.review_service import (
    AiEngineeringReviewService,
)
from electrical_project_analyzer.application.analysis_result import (
    ProjectAnalysisResult,
)
from electrical_project_analyzer.application.analysis_service import (
    ProjectAnalysisServiceProtocol,
)
from electrical_project_analyzer.application.excel_analysis_exporter import (
    ExcelAnalysisExporter,
)
from electrical_project_analyzer.ui.ai_review_worker import (
    AiReviewWorker,
)
from electrical_project_analyzer.ui.analysis_worker import (
    AnalysisWorker,
)
from electrical_project_analyzer.ui.widgets.ai_review_widget import (
    AiReviewWidget,
)
from electrical_project_analyzer.ui.widgets.bom_widget import (
    BomWidget,
)
from electrical_project_analyzer.ui.widgets.findings_widget import (
    FindingsWidget,
)
from electrical_project_analyzer.ui.widgets.motor_circuits_widget import (
    MotorCircuitsWidget,
)
from electrical_project_analyzer.ui.widgets.project_summary_widget import (
    ProjectSummaryWidget,
)


class MainWindow(QMainWindow):
    """Main desktop application window."""

    def __init__(
        self,
        analysis_service: ProjectAnalysisServiceProtocol,
        exporter: ExcelAnalysisExporter,
        ai_service: AiEngineeringReviewService | None = None,
    ) -> None:
        super().__init__()

        self._analysis_service = analysis_service
        self._exporter = exporter
        self._ai_service = ai_service

        self._selected_pdf_path: Path | None = None
        self._last_result: ProjectAnalysisResult | None = None
        self._current_ai_input: AiEngineeringReviewInput | None = None

        self._analysis_thread: QThread | None = None
        self._analysis_worker: AnalysisWorker | None = None
        self._ai_thread: QThread | None = None
        self._ai_worker: AiReviewWorker | None = None

        self.setWindowTitle("Electrical Project Analyzer")
        self.resize(
            1500,
            850,
        )

        self._build_ui()
        self._set_initial_state()

    @property
    def last_result(
        self,
    ) -> ProjectAnalysisResult | None:
        """Return the latest successful analysis result."""

        return self._last_result

    @property
    def analysis_thread(
        self,
    ) -> QThread | None:
        """Return the active analysis thread."""

        return self._analysis_thread

    def _build_ui(self) -> None:
        central_widget = QWidget()
        root_layout = QVBoxLayout(central_widget)

        file_layout = QHBoxLayout()

        file_layout.addWidget(QLabel("PDF:"))

        self.pdf_path_edit = QLineEdit()
        self.pdf_path_edit.setReadOnly(True)
        self.pdf_path_edit.setPlaceholderText("Select an electrical project PDF.")

        file_layout.addWidget(
            self.pdf_path_edit,
            stretch=1,
        )

        self.select_pdf_button = QPushButton("Select PDF")
        self.select_pdf_button.clicked.connect(self._select_pdf)

        self.analyze_button = QPushButton("Analyze")
        self.analyze_button.clicked.connect(self._start_analysis)

        self.export_button = QPushButton("Excel Export")
        self.export_button.clicked.connect(self._export_excel)

        self.ai_review_button = QPushButton("AI Review")
        self.ai_review_button.clicked.connect(self._start_ai_review)

        file_layout.addWidget(self.select_pdf_button)
        file_layout.addWidget(self.analyze_button)
        file_layout.addWidget(self.export_button)
        file_layout.addWidget(self.ai_review_button)

        root_layout.addLayout(file_layout)

        progress_layout = QHBoxLayout()

        self.status_label = QLabel("Select a PDF to begin.")

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(
            0,
            100,
        )
        self.progress_bar.setValue(0)

        progress_layout.addWidget(
            self.status_label,
            stretch=1,
        )
        progress_layout.addWidget(self.progress_bar)

        root_layout.addLayout(progress_layout)

        self.tab_widget = QTabWidget()

        self.project_summary_widget = ProjectSummaryWidget()
        self.bom_widget = BomWidget()
        self.motor_circuits_widget = MotorCircuitsWidget()
        self.findings_widget = FindingsWidget()
        self.ai_review_widget = AiReviewWidget()

        self.tab_widget.addTab(
            self.project_summary_widget,
            "Project Summary",
        )
        self.tab_widget.addTab(
            self.bom_widget,
            "BOM",
        )
        self.tab_widget.addTab(
            self.motor_circuits_widget,
            "Motor Circuits",
        )
        self.tab_widget.addTab(
            self.findings_widget,
            "Engineering Findings",
        )
        self.tab_widget.addTab(
            self.ai_review_widget,
            "AI Review",
        )

        root_layout.addWidget(
            self.tab_widget,
            stretch=1,
        )

        self.finding_summary_label = QLabel(
            "PASS: 0 | WARNING: 0 | ERROR: 0 | REVIEW: 0"
        )

        root_layout.addWidget(self.finding_summary_label)

        self.setCentralWidget(central_widget)

    def _set_initial_state(self) -> None:
        self.analyze_button.setEnabled(False)
        self.export_button.setEnabled(False)
        self.ai_review_button.setEnabled(False)

    def set_selected_pdf_path(
        self,
        pdf_path: Path,
    ) -> None:
        """Set a PDF path without opening a file dialog."""

        self._selected_pdf_path = pdf_path
        self.pdf_path_edit.setText(str(pdf_path))
        self.analyze_button.setEnabled(True)
        self.status_label.setText("PDF selected. Ready to analyze.")

    @Slot()
    def _select_pdf(self) -> None:
        selected_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Electrical Project PDF",
            "",
            "PDF Files (*.pdf)",
        )

        if not selected_path:
            return

        self.set_selected_pdf_path(Path(selected_path))

    def _set_analysis_busy(
        self,
        busy: bool,
    ) -> None:
        self.select_pdf_button.setEnabled(not busy)
        self.analyze_button.setEnabled(not busy and self._selected_pdf_path is not None)
        self.export_button.setEnabled(not busy and self._last_result is not None)

        ai_available = self._ai_service is not None

        self.ai_review_button.setEnabled(
            not busy and self._last_result is not None and ai_available
        )

    @Slot()
    def _start_analysis(self) -> None:
        if self._selected_pdf_path is None:
            return

        if self._analysis_thread is not None:
            return

        self._last_result = None
        self.export_button.setEnabled(False)
        self.ai_review_button.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("Starting analysis...")
        self._set_analysis_busy(True)

        thread = QThread(self)
        worker = AnalysisWorker(
            service=self._analysis_service,
            pdf_path=self._selected_pdf_path,
        )

        worker.moveToThread(thread)

        thread.started.connect(worker.run)
        worker.progress_changed.connect(self._on_analysis_progress)
        worker.completed.connect(self._on_analysis_completed)
        worker.failed.connect(self._on_analysis_failed)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(self._on_analysis_thread_finished)

        self._analysis_thread = thread
        self._analysis_worker = worker

        thread.start()

    @Slot(int, str)
    def _on_analysis_progress(
        self,
        percentage: int,
        message: str,
    ) -> None:
        self.progress_bar.setValue(percentage)
        self.status_label.setText(message)

    @Slot(object)
    def _on_analysis_completed(
        self,
        result: object,
    ) -> None:
        if not isinstance(
            result,
            ProjectAnalysisResult,
        ):
            self._on_analysis_failed("Analysis service returned an invalid result.")
            return

        self._last_result = result

        self.project_summary_widget.set_summary(result.project_summary)
        self.bom_widget.set_rows(result.bom_rows)
        self.motor_circuits_widget.set_rows(result.motor_circuits)
        self.findings_widget.set_findings(result.finding_report.findings)

        summary = result.finding_report.summary

        self.finding_summary_label.setText(
            f"PASS: {summary.pass_count} | "
            f"WARNING: {summary.warning_count} | "
            f"ERROR: {summary.error_count} | "
            f"REVIEW: {summary.review_count}"
        )

        self.progress_bar.setValue(100)
        self.status_label.setText("Analysis completed.")

        self.export_button.setEnabled(True)
        self.ai_review_button.setEnabled(self._ai_service is not None)

    @Slot(str)
    def _on_analysis_failed(
        self,
        message: str,
    ) -> None:
        self.status_label.setText("Analysis failed.")

        QMessageBox.critical(
            self,
            "Analysis Error",
            message,
        )

    @Slot()
    def _on_analysis_thread_finished(
        self,
    ) -> None:
        self._analysis_thread = None
        self._analysis_worker = None
        self._set_analysis_busy(False)

    @Slot()
    def _export_excel(self) -> None:
        if self._last_result is None:
            return

        default_name = self._last_result.pdf_path.stem + "_analysis.xlsx"

        output_path_text, _ = QFileDialog.getSaveFileName(
            self,
            "Save Excel Analysis Report",
            default_name,
            "Excel Workbook (*.xlsx)",
        )

        if not output_path_text:
            return

        try:
            exported_path = self._exporter.export(
                self._last_result,
                Path(output_path_text),
            )
        except Exception as error:
            QMessageBox.critical(
                self,
                "Export Error",
                str(error),
            )
            return

        self.status_label.setText(f"Excel report saved: {exported_path}")

        QMessageBox.information(
            self,
            "Export Completed",
            f"Excel report saved to:\n{exported_path}",
        )

    def _build_ai_input(
        self,
    ) -> AiEngineeringReviewInput:
        if self._last_result is None:
            raise RuntimeError("Analysis result is unavailable.")

        summary = self._last_result.project_summary

        return AiEngineeringReviewInput.from_finding_report(
            report=self._last_result.finding_report,
            project_name=summary.project_name,
            project_id=summary.project_id,
            total_power_kw=summary.total_power_kw,
            rated_current_a=summary.rated_current_a,
            rated_voltage_v=summary.rated_voltage_v,
            assumptions=(
                ("Motor current checks may use assumed power factor and efficiency."),
                ("Cable checks depend on available installation conditions."),
                ("AI does not change deterministic engineering results."),
            ),
        )

    @Slot()
    def _start_ai_review(self) -> None:
        if (
            self._last_result is None
            or self._ai_service is None
            or self._ai_thread is not None
        ):
            return

        review_input = self._build_ai_input()

        self._current_ai_input = review_input
        self.ai_review_widget.set_busy()
        self.ai_review_button.setEnabled(False)
        self.status_label.setText("Generating AI engineering review...")

        thread = QThread(self)
        worker = AiReviewWorker(
            service=self._ai_service,
            review_input=review_input,
        )

        worker.moveToThread(thread)

        thread.started.connect(worker.run)
        worker.completed.connect(self._on_ai_review_completed)
        worker.failed.connect(self._on_ai_review_failed)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(self._on_ai_thread_finished)

        self._ai_thread = thread
        self._ai_worker = worker

        thread.start()

    @Slot(object)
    def _on_ai_review_completed(
        self,
        review: object,
    ) -> None:
        if (
            not isinstance(
                review,
                AiEngineeringReview,
            )
            or self._current_ai_input is None
        ):
            self._on_ai_review_failed("AI service returned an invalid result.")
            return

        self.ai_review_widget.set_review(
            review_input=self._current_ai_input,
            review=review,
        )

        self.tab_widget.setCurrentWidget(self.ai_review_widget)

        self.status_label.setText("AI engineering review completed.")

    @Slot(str)
    def _on_ai_review_failed(
        self,
        message: str,
    ) -> None:
        self.ai_review_widget.set_error(message)
        self.status_label.setText("AI engineering review failed.")

        QMessageBox.warning(
            self,
            "AI Review Error",
            message,
        )

    @Slot()
    def _on_ai_thread_finished(
        self,
    ) -> None:
        self._ai_thread = None
        self._ai_worker = None

        self.ai_review_button.setEnabled(
            self._last_result is not None and self._ai_service is not None
        )
