from database.connection import Database
from database.crud import personal

from entities.person import PersonalShortView, Person
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel


class PersonalOverViewModel(BaseTableModel[Person]):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["enhet", "befattning_plut_name", "efternamn", "fornamn", "epost", "tel1", "tel2", "adress", "postnummer", "postort", "arbete", "befattning_prio_name", "i_befattning_sedan", "grad_name", "grad_sedan"]
        self._headers = ["Enhet", "Befattning", "Efternamn", "Förnamn", "E-post", "Tel.", "Alt. tel.", "Adress", "Postnummer", "Postort", "Arbete", "Befattning PRIO", "Befattning sedan", "Grad", "Grad sedan"]
        self.set_data(personal.select_persons(db))

        self._event_handler.personal_changed.connect(self.refresh)
        self._event_handler.plutonsbefattningar_personal_changed.connect(self.refresh)
        self._event_handler.underenheter_changed.connect(self.refresh)
        self._event_handler.plutonsbefattningar_changed.connect(self.refresh)


    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(personal.select_persons(self._db))