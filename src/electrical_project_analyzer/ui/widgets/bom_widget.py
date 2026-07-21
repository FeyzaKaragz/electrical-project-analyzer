from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from electrical_project_analyzer.application.analysis_result import (
    BomViewRow,
)
from electrical_project_analyzer.ui.models.bom_table_model import (
    BomTableModel,
)


class BomWidget(QWidget):
    """Display BOM rows in a read-only table."""

    def __init__(self) -> None:
        super().__init__()

        self.model = BomTableModel()

        self.table_view = QTableView()
        self.table_view.setModel(self.model)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table_view.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table_view.horizontalHeader().setStretchLastSection(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.table_view)

    def set_rows(
        self,
        rows: tuple[BomViewRow, ...],
    ) -> None:
        """Display new BOM rows."""

        self.model.set_rows(rows)
