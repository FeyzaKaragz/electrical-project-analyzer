from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from electrical_project_analyzer.application.analysis_result import (
    BomViewRow,
    MotorCircuitViewRow,
    ProjectAnalysisResult,
    ProjectSummaryData,
)
from electrical_project_analyzer.findings.finding_report import FindingReport
from electrical_project_analyzer.review.check_result import CheckResult
from electrical_project_analyzer.review.check_severity import CheckSeverity

ProgressCallback = Callable[[int, str], None]


class ProjectAnalysisServiceProtocol(Protocol):
    """Interface used by the desktop analysis worker."""

    def analyze(
        self,
        pdf_path: Path,
        progress_callback: ProgressCallback | None = None,
    ) -> ProjectAnalysisResult:
        """Analyze one PDF and return UI-ready data."""


def _report_progress(
    callback: ProgressCallback | None,
    percentage: int,
    message: str,
) -> None:
    if callback is not None:
        callback(
            percentage,
            message,
        )


class DemoProjectAnalysisService:
    """Temporary service used while building the desktop interface."""

    def analyze(
        self,
        pdf_path: Path,
        progress_callback: ProgressCallback | None = None,
    ) -> ProjectAnalysisResult:
        """Return representative analysis data for UI development."""

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file does not exist: {pdf_path}")

        if pdf_path.suffix.casefold() != ".pdf":
            raise ValueError("The selected file must have a .pdf extension.")

        _report_progress(
            progress_callback,
            10,
            "Opening PDF",
        )

        project_summary = ProjectSummaryData(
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

        _report_progress(
            progress_callback,
            35,
            "Preparing BOM",
        )

        bom_rows = (
            BomViewRow(
                category="VFD",
                manufacturer="Wetech",
                model="WD770-13A-4",
                description="5.5 kW variable frequency drive",
                quantity=1,
                source_page=3,
                review_status="Validated",
            ),
            BomViewRow(
                category="MCB",
                manufacturer="ABB",
                model="S203-C25",
                description="3-pole C25 miniature circuit breaker",
                quantity=1,
                source_page=3,
                review_status="Validated",
            ),
            BomViewRow(
                category="ELCB",
                manufacturer="ABB",
                model="F204 B-25/0.03",
                description="4-pole 25 A 30 mA residual device",
                quantity=1,
                source_page=3,
                review_status="Validated",
            ),
        )

        _report_progress(
            progress_callback,
            60,
            "Preparing motor circuits",
        )

        motor_circuits = (
            MotorCircuitViewRow(
                page_number=3,
                circuit_name="ODS-1000 Pump",
                motor_tag="-3M1",
                motor_power_kw=4.0,
                motor_current_a=7.23,
                motor_voltage_v=400.0,
                vfd_model="WD770-13A-4",
                vfd_power_kw=5.5,
                vfd_current_a=13.0,
                mcb_model="S203-C25",
                mcb_current_a=25.0,
                elcb_model="F204 B-25/0.03",
                elcb_current_a=25.0,
                cable_tag="-3W1",
                cable_type="2XSLCH-JB",
                cable_section_mm2=4.0,
            ),
            MotorCircuitViewRow(
                page_number=4,
                circuit_name="ODS-2000 Pump",
                motor_tag="-4M1",
                motor_power_kw=7.5,
                motor_current_a=13.55,
                motor_voltage_v=400.0,
                vfd_model="Example VFD",
                vfd_power_kw=7.5,
                vfd_current_a=17.0,
                mcb_model="S203-C32",
                mcb_current_a=32.0,
                elcb_model="F204 B-25/0.03",
                elcb_current_a=25.0,
                cable_tag="-4W1",
                cable_type="2XSLCH-JB",
                cable_section_mm2=4.0,
            ),
        )

        _report_progress(
            progress_callback,
            80,
            "Preparing engineering findings",
        )

        check_results = [
            CheckResult(
                rule_code="RCD_CURRENT_001",
                severity=CheckSeverity.ERROR,
                message=(
                    "RCD nominal current is lower than the upstream protection current."
                ),
                page_number=4,
                circuit_name="ODS-2000 Pump",
                actual_value="25 A",
                expected_value=">= 32 A",
                recommendation=(
                    "Review RCD nominal current and protection coordination."
                ),
            ),
            CheckResult(
                rule_code="CABLE_MCB_001",
                severity=CheckSeverity.REVIEW,
                message=(
                    "Cable ampacity cannot be confirmed because "
                    "installation conditions are missing."
                ),
                page_number=3,
                circuit_name="ODS-1000 Pump",
                recommendation=("Enter installation method and correction factors."),
            ),
            CheckResult(
                rule_code="MOTOR_DATA_001",
                severity=CheckSeverity.PASS,
                message="Required motor data is available.",
                page_number=3,
                circuit_name="ODS-1000 Pump",
            ),
        ]

        report = FindingReport.from_check_result_groups(check_results)

        _report_progress(
            progress_callback,
            100,
            "Analysis completed",
        )

        return ProjectAnalysisResult(
            pdf_path=pdf_path,
            project_summary=project_summary,
            bom_rows=bom_rows,
            motor_circuits=motor_circuits,
            finding_report=report,
        )
