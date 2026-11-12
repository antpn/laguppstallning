from datetime import datetime, date
from typing import TypeVar, Generic, Any

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from entities.entities import Entity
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
