from database.connection import Database
from database.crud import plutonsbefattningar_personal
from entities.plutonsbefattningar import PlutonsBefattningarPersonal
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel


class PersonalBefattningarViewModel(BaseTableModel[PlutonsBefattningarPersonal]):
    def __init__(self, db: Database, event_handler: DataEvents) -> None:
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["enhet", "befattning", "namn"]
        self._headers = ["Enhet", "Befattning", "Namn"]

        self._event_handler.plutonsbefattningar_personal_changed.connect(self.refresh)
        self._event_handler.underenheter_changed.connect(self.refresh)
        self._event_handler.plutonsbefattningar_changed.connect(self.refresh)
        self._event_handler.personal_changed.connect(self.refresh)

        self.refresh()

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(plutonsbefattningar_personal.select_personal_befattningar_view(self._db))