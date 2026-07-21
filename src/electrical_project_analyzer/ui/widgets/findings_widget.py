from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.ui.models.finding_table_model import (
    FindingTableModel,
)

FINDING_FILTERS = (
    "ACTIONABLE",
    "ALL",
    "ERROR",
    "WARNING",
    "REVIEW",
    "PASS",
)


class FindingsWidget(QWidget):
    """Display and filter engineering findings."""

    def __init__(self) -> None:
        super().__init__()

        self.model = FindingTableModel()

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(FINDING_FILTERS)
        self.filter_combo.currentTextChanged.connect(self.model.set_filter)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Filter:"))
        filter_layout.addWidget(self.filter_combo)
        filter_layout.addStretch()

        self.table_view = QTableView()
        self.table_view.setModel(self.model)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setWordWrap(True)
        self.table_view.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_view.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table_view.horizontalHeader().setStretchLastSection(True)

        layout = QVBoxLayout(self)
        layout.addLayout(filter_layout)
        layout.addWidget(self.table_view)

    def set_findings(
        self,
        findings: tuple[EngineeringFinding, ...],
    ) -> None:
        """Display a new finding collection."""

        self.filter_combo.setCurrentText("ACTIONABLE")
        self.model.set_filter("ACTIONABLE")
        self.model.set_rows(findings)
