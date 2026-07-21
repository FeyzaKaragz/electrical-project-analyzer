from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from electrical_project_analyzer.application.analysis_result import (
    MotorCircuitViewRow,
)
from electrical_project_analyzer.ui.models.motor_circuit_table_model import (
    MotorCircuitTableModel,
)


class MotorCircuitsWidget(QWidget):
    """Display extracted motor circuits."""

    def __init__(self) -> None:
        super().__init__()

        self.model = MotorCircuitTableModel()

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

        layout = QVBoxLayout(self)
        layout.addWidget(self.table_view)

    def set_rows(
        self,
        rows: tuple[MotorCircuitViewRow, ...],
    ) -> None:
        """Display new motor circuit rows."""

        self.model.set_rows(rows)
