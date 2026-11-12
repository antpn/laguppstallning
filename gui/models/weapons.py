from PySide6.QtCore import QModelIndex, Qt

from database.connection import Database
from database.crud import platser_kassun
from entities.kassunlista import KassunlistaPersonal
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel


class WeaponsModel(BaseTableModel[KassunlistaPersonal]):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["omrade", "placering", "namn", "vpn_nr", "vpn_rodpunkt", "vpn_las", "ksp_grg", "vpn_kommentar", "vpn_inventerat"]
        self._headers = ["Område", "Placering", "Namn", "Vapennummer", "Rödpunkt ID", "Vapenlås ID", "Ksp/grg nummer", "Kommentar", "Inventerat"]
        self.set_data(platser_kassun.select_kassunlista_view(self._db))

        self._event_handler.personal_changed.connect(self.refresh)
        self._event_handler.platser_kassun_changed.connect(self.refresh)
        self._event_handler.omr_kassun_change.connect(self.refresh)

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(platser_kassun.select_kassunlista_view(self._db))