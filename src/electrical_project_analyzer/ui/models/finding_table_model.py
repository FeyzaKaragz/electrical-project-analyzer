from PySide6.QtCore import (
    QAbstractTableModel,
    QModelIndex,
    Qt,
)

from electrical_project_analyzer.findings.engineering_finding import (
    EngineeringFinding,
)
from electrical_project_analyzer.review.check_severity import (
    CheckSeverity,
)

EMPTY_MODEL_INDEX = QModelIndex()

FINDING_COLUMNS = (
    (
        "Severity",
        "severity",
    ),
    (
        "Rule Code",
        "rule_code",
    ),
    (
        "Page",
        "page_number",
    ),
    (
        "Circuit",
        "circuit_name",
    ),
    (
        "Message",
        "message",
    ),
    (
        "Actual",
        "actual_value",
    ),
    (
        "Expected",
        "expected_value",
    ),
    (
        "Recommendation",
        "recommendation",
    ),
)


class FindingTableModel(QAbstractTableModel):
    """Qt table model with severity filtering."""

    def __init__(
        self,
        rows: tuple[EngineeringFinding, ...] = (),
    ) -> None:
        super().__init__()
        self._all_rows = rows
        self._visible_rows: tuple[
            EngineeringFinding,
            ...,
        ] = ()
        self._filter_value = "ACTIONABLE"
        self._apply_filter()

    @property
    def filter_value(self) -> str:
        """Return the currently active filter."""

        return self._filter_value

    def set_rows(
        self,
        rows: tuple[EngineeringFinding, ...],
    ) -> None:
        """Replace all finding rows."""

        self.beginResetModel()
        self._all_rows = rows
        self._apply_filter()
        self.endResetModel()

    def set_filter(
        self,
        filter_value: str,
    ) -> None:
        """Apply one severity filter."""

        self.beginResetModel()
        self._filter_value = filter_value
        self._apply_filter()
        self.endResetModel()

    def _apply_filter(self) -> None:
        if self._filter_value == "ALL":
            self._visible_rows = self._all_rows
            return

        if self._filter_value == "ACTIONABLE":
            self._visible_rows = tuple(
                finding
                for finding in self._all_rows
                if finding.severity is not CheckSeverity.PASS
            )
            return

        self._visible_rows = tuple(
            finding
            for finding in self._all_rows
            if finding.severity.value == self._filter_value
        )

    def rowCount(
        self,
        parent: QModelIndex = EMPTY_MODEL_INDEX,
    ) -> int:
        if parent.isValid():
            return 0

        return len(self._visible_rows)

    def columnCount(
        self,
        parent: QModelIndex = EMPTY_MODEL_INDEX,
    ) -> int:
        if parent.isValid():
            return 0

        return len(FINDING_COLUMNS)

    def data(
        self,
        index: QModelIndex,
        role: int = Qt.ItemDataRole.DisplayRole,
    ) -> object | None:
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None

        finding = self._visible_rows[index.row()]

        attribute_name = FINDING_COLUMNS[index.column()][1]

        value = getattr(
            finding,
            attribute_name,
        )

        if isinstance(value, CheckSeverity):
            return value.value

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
            return FINDING_COLUMNS[section][0]

        return section + 1
