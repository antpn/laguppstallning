from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QComboBox,
    QLineEdit, QCheckBox, QDialogButtonBox, QWidget
)

from database.connection import Database
from database.crud import personal_kompetens, kompetenser
from entities.kompetenser import PersonalKompetenserView, PersonalKompetens
from gui.models.signals import DataEvents
from gui.views.utils import spara_avbryt_buttons


class CompetencyDialog(QDialog):
    def __init__(self, db: Database, competency: PersonalKompetenserView, event_hander:DataEvents, parent:QWidget|None = None):
        super().__init__(parent=parent)
        self._db = db
        self._events = event_hander
        self._competency = competency
        # If kompetens_id is None this is an insert new, else it's update
        self._create = True if self._competency.kompetens_id is None else False

        self.setWindowTitle("Kompetens")

        # --- Input fields ---
        self.competency_type = QComboBox()
        self._fill_competency_types()
        self.year = QLineEdit()
        self.valid = QCheckBox("Giltig")
        self.comment = QLineEdit()

        form = QFormLayout()
        form.addRow("Kompetens", self.competency_type)
        form.addRow("År", self.year)
        form.addRow("", self.valid)
        form.addRow("Kommentar", self.comment)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self._on_accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

        # Fill fields if edit
        if not self._create:
            self._load_existing()

    def _fill_competency_types(self):
        self.competency_type.clear()
        for c in kompetenser.select_all(self._db):
            self.competency_type.addItem(c.kompetens, c.id)  # visa kompetens, spara id

    def _load_existing(self):
        """Fyll fälten från den kompetens som redigeras."""
        comp_index = self.competency_type.findData(self._competency.kompetens_id)
        self.competency_type.setCurrentIndex(comp_index)
        self.year.setText(str(self._competency.year or ""))
        self.valid.setChecked(bool(self._competency.giltig=='Ja'))
        self.comment.setText(self._competency.kommentar or "")

    def _on_accept(self):
        """Bygg ihop kompetensen och spara till databasen."""
        competency = PersonalKompetens(
            personal_id=self._competency.personal_id,
            kompetens_id=self.competency_type.currentData(),
            year=self.year.text(),
            giltig='Ja' if self.valid.isChecked() else 'Nej',
            kommentar=self.comment.text()
        )
        if self._create:
            personal_kompetens.personal_kompentens_insert(self._db, competency)  # ny
        else:
            personal_kompetens.personal_kompentens_update(self._db, self._competency.kompetens_id, competency)  # redigera
        self._events.personal_kompetens_changed.emit()
        self.accept()  # stäng dialogen med "sparad"
