from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    Qt,
)

from electrical_project_analyzer.application.analysis_result import (
    BomViewRow,
)

EMPTY_MODEL_INDEX = QModelIndex()

BOM_COLUMNS = (
    (
        "Category",
        "category",
    ),
    (
        "Manufacturer",
        "manufacturer",
    ),
    (
        "Model",
        "model",
    ),
    (
        "Description",
        "description",
    ),
    (
        "Quantity",
        "quantity",
    ),
    (
        "Source Page",
        "source_page",
    ),
    (
        "Review Status",
        "review_status",
    ),
)


class BomTableModel(QAbstractTableModel):
    """Qt table model for BOM rows."""

    def __init__(
        self,
        rows: tuple[BomViewRow, ...] = (),
    ) -> None:
        super().__init__()
        self._rows = rows

    def set_rows(
        self,
        rows: tuple[BomViewRow, ...],
    ) -> None:
        """Replace all rows."""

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

        return len(BOM_COLUMNS)

    def data(
        self,
        index: QModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> object | None:
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None

        row = self._rows[index.row()]
        attribute_name = BOM_COLUMNS[index.column()][1]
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
            return BOM_COLUMNS[section][0]

        return section + 1
