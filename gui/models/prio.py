from PySide6.QtCore import QModelIndex, Qt

from database.connection import Database
from database.crud import priobefattningar
from entities.priobefattningar import Priobefattningar, PriobefattningarPersonal
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel

class PriobefattningarPersonalModel(BaseTableModel[PriobefattningarPersonal]):
    def __init__(self, db: Database, event_handler: DataEvents) -> None:
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["befattnings_id", "prio_befattning", "fodelsedatum", "namn", "i_befattning_sedan", "plut_befattning"]
        self._headers = ["Befattnings-ID", "Befattning", "Födelsedatum", "Namn", "PRIO-befattning sedan", "Befattning pluton" ]
        self.set_data(priobefattningar.select_prio_positions_and_persons(self._db))

        self._event_handler.priobefattningar_changed.connect(self.refresh)

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(priobefattningar.select_prio_positions_and_persons(self._db))

class PriobefattningarModel(BaseTableModel[Priobefattningar]):
    """
    Priobefattningar model
    Used in prio_settings_view.py
    """
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["befattnings_id", "befattning", "flera_ok"]
        self._headers = ["Befattnings-ID", "Befattning", "Flera i befattning OK"]
        self.set_data(priobefattningar.select_priobefattningar(self._db))

        self._event_handler.priobefattningar_changed.connect(self.refresh)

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
