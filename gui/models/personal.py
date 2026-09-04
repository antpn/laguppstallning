from database.connection import Database

from database.crud import personal_short_view
from entities.person import PersonalShortView
from gui.models.utils import BaseTableModel


class PersonalOverViewModel(BaseTableModel[PersonalShortView]):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["enhet", "befattning", "efternamn", "fornamn", "epost", "tel1", "tel2", "adress", "postnummer", "postort", "arbete", "prio_befattning", "i_befattning_sedan", "grad", "grad_sedan"]
        self._headers = ["Enhet", "Befattning", "Efternamn", "Förnamn", "E-post", "Tel.", "Alt. tel.", "Adress", "Postnummer", "Postort", "Arbete", "Befattning PRIO", "Befattning sedan", "Grad", "Grad sedan"]
        self.set_data(personal_short_view.select_all(db))

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(personal_short_view.select_all(self._db))