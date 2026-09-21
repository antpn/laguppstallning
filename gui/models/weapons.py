from PySide6.QtCore import QModelIndex, Qt

from database.connection import Database
from database.crud import kassunlista
from entities.kassunlista import KassunlistaView
from gui.models.utils import BaseTableModel


class WeaponsModel(BaseTableModel[KassunlistaView]):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["omrade", "placering", "namn", "vpn_nr", "vpn_rodpunkt", "vpn_las", "ksp_grg", "vpn_kommentar", "vpn_inventerat"]
        self._headers = ["Område", "Placering", "Namn", "Vapennummer", "Rödpunkt ID", "Vapenlås ID", "Ksp/grg nummer", "Kommentar", "Inventerat"]
        self.set_data(kassunlista.select_kassunlista_view(self._db))

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(kassunlista.select_kassunlista_view(self._db))