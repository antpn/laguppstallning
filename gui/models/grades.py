from database.connection import Database
from database.crud import grader
from entities.grader import GradesTable
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel


class GradeModel(BaseTableModel[GradesTable]):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(event_handler)
        self._db = db
        # Vilka fält som visas som kolumner, och deras rubriker
        self._fields = ["forkortning", "grad"]
        self._headers = ["Förkortning", "Grad"]
        self.set_data(grader.select_all(self._db))

        self._event_handler.grader_changed.connect(self.refresh)

    def refresh(self) -> None:
        """Reload data from the database (call after edits elsewhere)."""
        self.set_data(grader.select_all(self._db))
