from database.connection import Database
from database.crud import kompetenser
from entities.kompetenser import Kompetens
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel


class CompetenceModel(BaseTableModel[Kompetens]):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["kompetens"]
        self._headers = ["Kompetens"]
        self.set_data(kompetenser.select_all(self._db))

        self._event_handler.kompetenser_changed.connect(self.refresh)

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(kompetenser.select_all(self._db))