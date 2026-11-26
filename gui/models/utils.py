from datetime import datetime, date
from typing import TypeVar, Generic

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtGui import QFont

from entities.entities import Entity
from entities.misc import Pivot
from gui.models.signals import DataEvents

T = TypeVar("T", bound=Entity)


class BaseTableModel(QAbstractTableModel, Generic[T]):
    def __init__(self, event_handler: DataEvents):
        super().__init__()
        # Vilka fält som visas som kolumner, och deras rubriker
        self._headers: list[str] = [] # Header names for the table
        self._fields: list[str] = []  # Corresponding names in the _data dataclass
        self._data: list[T] = []
        self._event_handler = event_handler

    def rowCount(self, parent=QModelIndex()) -> int:
        return len(self._data)

    def columnCount(self, parent=QModelIndex()) -> int:
        return len(self._headers)

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            row = self._data[index.row()]
            field = self._fields[index.column()]
            value = getattr(row, field)
            if value is None:
                value = ""
            elif isinstance(value, datetime):
                value = value.strftime("%Y-%m-%d %H:%M")
            elif isinstance(value, date):
                value = value.strftime("%Y-%m-%d")
            return value
        else:
            return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self._headers[section]
        return None

    def value_at_row(self, row: int) -> T:
        """Return the full row object for a given row."""
        return self._data[row]

    def set_data(self, data: list[T]) -> None:
        """Byt ut hela datamängden och rita om."""
        self.beginResetModel()
        self._data = data
        self.endResetModel()

    def refresh(self) -> None:
        """
        Placeholder method to refresh the table. Should be overridden and implemented in subclasses.
        :return: None
        """
        raise NotImplementedError


class PivotModel(QAbstractTableModel):
    """Read-only modell för en Pivot, med valfri summarad och summakolumn."""

    SUM_STR = "Summa"

    def __init__(self, pivot: Pivot | None = None, *, visa_summor: bool = True,
                 visa_nollor: bool = True, parent=None):
        super().__init__(parent)
        self._pivot = pivot or Pivot([], [], [])
        self._visa_summor = visa_summor
        self._visa_nollor = visa_nollor
        self._fet = QFont()
        self._fet.setBold(True)

    def set_pivot(self, pivot: Pivot) -> None:
        """Byt data, t.ex. efter set_pivot(hamta_pivot(con))."""
        self.beginResetModel()
        self._pivot = pivot
        self.endResetModel()

    # -- Hjälpare

    def _har_summor(self) -> bool:
        return self._visa_summor and bool(self._pivot.rader) and bool(self._pivot.kolumner)

    def _ar_summarad(self, rad: int) -> bool:
        return self._har_summor() and rad == len(self._pivot.rader)

    def _ar_summakolumn(self, kol: int) -> bool:
        return self._har_summor() and kol == len(self._pivot.kolumner)

    def varde(self, rad: int, kol: int) -> int:
        p = self._pivot
        summarad, summakol = self._ar_summarad(rad), self._ar_summakolumn(kol)
        if summarad and summakol:
            return p.totalsumma
        if summarad:
            return p.kolumnsummor[kol]
        if summakol:
            return p.radsummor[rad]
        return p.varden[rad][kol]

    # -- Qt-API

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return len(self._pivot.rader) + (1 if self._har_summor() else 0)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return len(self._pivot.kolumner) + (1 if self._har_summor() else 0)

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        rad, kol = index.row(), index.column()
        ar_summa = self._ar_summarad(rad) or self._ar_summakolumn(kol)

        if role == Qt.ItemDataRole.DisplayRole:
            v = self.varde(rad, kol)
            return "" if v == 0 and not self._visa_nollor and not ar_summa else v
        if role == Qt.ItemDataRole.UserRole:  # Rått tal, oavsett visning
            return self.varde(rad, kol)
        if role == Qt.ItemDataRole.TextAlignmentRole:
            return Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        if role == Qt.ItemDataRole.FontRole and ar_summa:
            return self._fet
        return None

    def headerData(self, section: int, orientation: Qt.Orientation,
                   role: int = Qt.ItemDataRole.DisplayRole):
        horisontell = orientation == Qt.Orientation.Horizontal
        etiketter = self._pivot.kolumner if horisontell else self._pivot.rader
        ar_summa = section == len(etiketter)

        if role == Qt.ItemDataRole.DisplayRole:
            return self.SUMMA if ar_summa else etiketter[section]
        if role == Qt.ItemDataRole.FontRole and ar_summa:
            return self._fet
        return None

