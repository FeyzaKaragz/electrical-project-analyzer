from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from electrical_project_analyzer.application.analysis_result import (
    ProjectAnalysisResult,
)


def _write_table(
    worksheet: Worksheet,
    headers: tuple[str, ...],
    rows: list[tuple[Any, ...]],
) -> None:
    worksheet.append(headers)

    for row in rows:
        worksheet.append(row)

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions


def _set_column_widths(
    worksheet: Worksheet,
) -> None:
    for column_cells in worksheet.columns:
        values = [str(cell.value) for cell in column_cells if cell.value is not None]

        if not values:
            continue

        maximum_length = max(len(value) for value in values)

        column_letter = column_cells[0].column_letter

        worksheet.column_dimensions[column_letter].width = min(
            maximum_length + 2,
            60,
        )


class ExcelAnalysisExporter:
    """Export one desktop analysis result to an Excel workbook."""

    def export(
        self,
        result: ProjectAnalysisResult,
        output_path: Path,
    ) -> Path:
        """Create an Excel workbook and return its path."""

        if output_path.suffix.casefold() != ".xlsx":
            output_path = output_path.with_suffix(".xlsx")

        workbook = Workbook()

        summary_sheet = workbook.active
        summary_sheet.title = "Summary"

        for label, value in result.project_summary.display_rows():
            summary_sheet.append(
                (
                    label,
                    value,
                )
            )

        _set_column_widths(summary_sheet)

        bom_sheet = workbook.create_sheet("BOM")

        _write_table(
            bom_sheet,
            (
                "Category",
                "Manufacturer",
                "Model",
                "Description",
                "Quantity",
                "Source Page",
                "Review Status",
            ),
            [
                (
                    row.category,
                    row.manufacturer,
                    row.model,
                    row.description,
                    row.quantity,
                    row.source_page,
                    row.review_status,
                )
                for row in result.bom_rows
            ],
        )

        _set_column_widths(bom_sheet)

        motor_sheet = workbook.create_sheet("Motor Circuits")

        _write_table(
            motor_sheet,
            (
                "Page",
                "Circuit",
                "Motor Tag",
                "Motor Power kW",
                "Motor Current A",
                "Motor Voltage V",
                "VFD Model",
                "VFD Power kW",
                "VFD Current A",
                "MCB Model",
                "MCB Current A",
                "ELCB Model",
                "ELCB Current A",
                "Cable Tag",
                "Cable Type",
                "Cable Section mm2",
            ),
            [
                (
                    row.page_number,
                    row.circuit_name,
                    row.motor_tag,
                    row.motor_power_kw,
                    row.motor_current_a,
                    row.motor_voltage_v,
                    row.vfd_model,
                    row.vfd_power_kw,
                    row.vfd_current_a,
                    row.mcb_model,
                    row.mcb_current_a,
                    row.elcb_model,
                    row.elcb_current_a,
                    row.cable_tag,
                    row.cable_type,
                    row.cable_section_mm2,
                )
                for row in result.motor_circuits
            ],
        )

        _set_column_widths(motor_sheet)

        finding_sheet = workbook.create_sheet("Engineering Findings")

        _write_table(
            finding_sheet,
            (
                "Severity",
                "Rule Code",
                "Page",
                "Circuit",
                "Message",
                "Actual",
                "Expected",
                "Recommendation",
            ),
            [
                (
                    finding.severity.value,
                    finding.rule_code,
                    finding.page_number,
                    finding.circuit_name,
                    finding.message,
                    finding.actual_value,
                    finding.expected_value,
                    finding.recommendation,
                )
                for finding in result.finding_report.findings
            ],
        )

        _set_column_widths(finding_sheet)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        workbook.save(output_path)

        return output_path
