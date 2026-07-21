from dataclasses import dataclass
from pathlib import Path

from electrical_project_analyzer.findings.finding_report import FindingReport


def _format_optional_number(
    value: float | None,
    suffix: str,
) -> str:
    if value is None:
        return "-"

    return f"{value:g} {suffix}"


@dataclass(frozen=True, slots=True)
class ProjectSummaryData:
    """Project cover-page information displayed by the desktop UI."""

    project_name: str | None = None
    project_id: str | None = None
    total_power_kw: float | None = None
    rated_current_a: float | None = None
    rated_voltage_v: float | None = None
    control_voltage_v: float | None = None
    frequency_hz: float | None = None
    earthing_type: str | None = None
    ip_rating: str | None = None

    def display_rows(self) -> tuple[tuple[str, str], ...]:
        """Return label-value pairs for the summary widget."""

        return (
            (
                "Project Name",
                self.project_name or "-",
            ),
            (
                "Project ID",
                self.project_id or "-",
            ),
            (
                "Total Power",
                _format_optional_number(
                    self.total_power_kw,
                    "kW",
                ),
            ),
            (
                "Rated Current",
                _format_optional_number(
                    self.rated_current_a,
                    "A",
                ),
            ),
            (
                "Rated Voltage",
                _format_optional_number(
                    self.rated_voltage_v,
                    "V",
                ),
            ),
            (
                "Control Voltage",
                _format_optional_number(
                    self.control_voltage_v,
                    "V DC",
                ),
            ),
            (
                "Frequency",
                _format_optional_number(
                    self.frequency_hz,
                    "Hz",
                ),
            ),
            (
                "Earthing Type",
                self.earthing_type or "-",
            ),
            (
                "IP Rating",
                self.ip_rating or "-",
            ),
        )


@dataclass(frozen=True, slots=True)
class BomViewRow:
    """One BOM row prepared for display and export."""

    category: str
    manufacturer: str | None
    model: str | None
    description: str | None
    quantity: int
    source_page: int | None = None
    review_status: str | None = None


@dataclass(frozen=True, slots=True)
class MotorCircuitViewRow:
    """One extracted motor circuit prepared for display."""

    page_number: int
    circuit_name: str | None
    motor_tag: str | None
    motor_power_kw: float | None
    motor_current_a: float | None
    motor_voltage_v: float | None
    vfd_model: str | None
    vfd_power_kw: float | None
    vfd_current_a: float | None
    mcb_model: str | None
    mcb_current_a: float | None
    elcb_model: str | None
    elcb_current_a: float | None
    cable_tag: str | None
    cable_type: str | None
    cable_section_mm2: float | None


@dataclass(frozen=True, slots=True)
class ProjectAnalysisResult:
    """Complete analysis result consumed by the desktop application."""

    pdf_path: Path
    project_summary: ProjectSummaryData
    bom_rows: tuple[BomViewRow, ...]
    motor_circuits: tuple[MotorCircuitViewRow, ...]
    finding_report: FindingReport
