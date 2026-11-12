from database.connection import Database

from database.crud import personal_kompetens
from entities.kompetenser import PersonalKompetenserView
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel


class KompetenserPersonModel(BaseTableModel[PersonalKompetenserView]):
    def __init__(self, db: Database, event_handler: DataEvents, personal_id: int):
        super().__init__(event_handler)
        self._db = db
        self._personal_id = personal_id
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["kompetens", "year", "giltig", "kommentar"]
        self._headers = ["Kompetens", "År", "Giltig", "Kommentar"]

        self._event_handler.personal_kompetens_changed.connect(self.refresh)

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(personal_kompetens.select_person(self._db, self._personal_id))