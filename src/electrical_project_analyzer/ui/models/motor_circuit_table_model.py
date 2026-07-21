from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    Qt,
)

from electrical_project_analyzer.application.analysis_result import (
    MotorCircuitViewRow,
)

EMPTY_MODEL_INDEX = QModelIndex()

MOTOR_COLUMNS = (
    (
        "Page",
        "page_number",
    ),
    (
        "Circuit",
        "circuit_name",
    ),
    (
        "Motor Tag",
        "motor_tag",
    ),
    (
        "Motor Power kW",
        "motor_power_kw",
    ),
    (
        "Motor Current A",
        "motor_current_a",
    ),
    (
        "Motor Voltage V",
        "motor_voltage_v",
    ),
    (
        "VFD Model",
        "vfd_model",
    ),
    (
        "VFD Power kW",
        "vfd_power_kw",
    ),
    (
        "VFD Current A",
        "vfd_current_a",
    ),
    (
        "MCB Model",
        "mcb_model",
    ),
    (
        "MCB Current A",
        "mcb_current_a",
    ),
    (
        "ELCB Model",
        "elcb_model",
    ),
    (
        "ELCB Current A",
        "elcb_current_a",
    ),
    (
        "Cable Tag",
        "cable_tag",
    ),
    (
        "Cable Type",
        "cable_type",
    ),
    (
        "Cable Section mm2",
        "cable_section_mm2",
    ),
)


class MotorCircuitTableModel(QAbstractTableModel):
    """Qt table model for extracted motor circuits."""

    def __init__(
        self,
        rows: tuple[MotorCircuitViewRow, ...] = (),
    ) -> None:
        super().__init__()
        self._rows = rows

    def set_rows(
        self,
        rows: tuple[MotorCircuitViewRow, ...],
    ) -> None:
        """Replace all motor circuit rows."""

        self.beginResetModel()
        self._rows = rows
        self.endResetModel()

    def rowCount(
        self,
        parent: QModelIndex = EMPTY_MODEL_INDEX,
    ) -> int:
        if parent.isValid():
            return 0

        return len(self._rows)

    def columnCount(
        self,
        parent: QModelIndex = EMPTY_MODEL_INDEX,
    ) -> int:
        if parent.isValid():
            return 0

        return len(MOTOR_COLUMNS)

    def data(
        self,
        index: QModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> object | None:
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None

        row = self._rows[index.row()]
        attribute_name = MOTOR_COLUMNS[index.column()][1]

        value = getattr(
            row,
            attribute_name,
        )

        if value is None:
            return ""

        return str(value)

    def headerData(
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> object | None:
        if role != Qt.ItemDataRole.DisplayRole:
            return None

        if orientation == Qt.Orientation.Horizontal:
            return MOTOR_COLUMNS[section][0]

        return section + 1
