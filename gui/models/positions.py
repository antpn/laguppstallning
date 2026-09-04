from database.connection import Database
from database.crud import plutonsbefattningar
from entities.plutonsbefattningar import PersonalBefattningarView
from gui.models.utils import BaseTableModel


class PersonalBefattningarViewModel(BaseTableModel[PersonalBefattningarView]):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["enhet", "befattning", "namn"]
        self._headers = ["Enhet", "Befattning", "Namn"]
        self.set_data(plutonsbefattningar.select_personal_befattningar_view(self._db))

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(plutonsbefattningar.select_personal_befattningar_view(self._db))