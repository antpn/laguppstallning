from database.connection import Database

from database.crud import kompetenser
from entities.kompetenser import PersonalKompetenserView
from gui.models.utils import BaseTableModel


class KompetenserPersonModel(BaseTableModel[PersonalKompetenserView]):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["kompetens", "year", "giltig", "kommentar"]
        self._headers = ["Kompetens", "År", "Giltig", "Kommentar"]

    def refresh(self, personal_id: int) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(kompetenser.select_person(self._db, personal_id))