from database.connection import Database

from database.crud import personal_kommentar
from entities.kommentar import PersonalKommentar
from gui.models.utils import BaseTableModel


class CommentsPersonModel(BaseTableModel[PersonalKommentar]):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["datum", "kommentar"]
        self._headers = ["Tidpunkt", "Kommentar"]

    def refresh(self, personal_id: int) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(personal_kommentar.select_person(self._db, personal_id))
