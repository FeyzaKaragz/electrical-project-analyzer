from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFormLayout,
    QLabel,
    QWidget,
)

from electrical_project_analyzer.application.analysis_result import (
    ProjectSummaryData,
)


class ProjectSummaryWidget(QWidget):
    """Display project cover-page information."""

    def __init__(self) -> None:
        super().__init__()

        self._value_labels: dict[str, QLabel] = {}

        layout = QFormLayout(self)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        empty_summary = ProjectSummaryData()

        for label_text, value_text in empty_summary.display_rows():
            value_label = QLabel(value_text)
            value_label.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )

            self._value_labels[label_text] = value_label

            layout.addRow(
                f"{label_text}:",
                value_label,
            )

    def set_summary(
        self,
        summary: ProjectSummaryData,
    ) -> None:
        """Update all displayed summary values."""

        for label_text, value_text in summary.display_rows():
            self._value_labels[label_text].setText(value_text)
