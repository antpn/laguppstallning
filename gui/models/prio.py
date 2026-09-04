from PySide6.QtCore import QModelIndex, Qt

from database.connection import Database
from database.crud import priobefattningar
from entities.priobefattningar import Priobefattningar
from gui.models.utils import BaseTableModel


class PriobefattningarModel(BaseTableModel[Priobefattningar]):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["befattnings_id", "befattning", "flera_ok"]
        self._headers = ["Befattnings-ID", "Befattning", "Flera i befattning OK"]
        self.set_data(priobefattningar.select_priobefattningar(self._db))

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(priobefattningar.select_priobefattningar(self._db))

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            field = self._fields[index.column()]
            if field == "flera_ok":
                row = self._data[index.row()]
                value = 'Nej' if row.flera_ok == 0 else 'Ja'
                return value
            else:
                return super().data(index, role)
        else:
            return None
