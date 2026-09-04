from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSizePolicy, QMessageBox, QLabel

from database.crud import personal
from .sections.overview_table import PersonalTabell
from .sections.personal_details import PersonDetails
from .sections.personal_relations import PersonalRelations
from ..utils import ja_nej_msg_box


class PersonalWindow(QWidget):
    def __init__(self, db):
        super().__init__()

        self._db = db

        # Varje sektion är sin egen widget – huvudfönstret ser bara dem
        self.section1 = PersonDetails(db)
        self.section2 = PersonalRelations(db)
        self.section3 = PersonalTabell(db)

        # Detaljvyn: ta bara den höjd innehållet behöver, väx inte
        self.section1.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)

        # Tabellen: låt den ta allt kvarvarande utrymme
        self.section2.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.section3.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        # Sätt ihop: splitter överst, knapprad under
        layout = QVBoxLayout()
        layout.addWidget(self.section1)
        layout.addWidget(self.section2)
        layout.addWidget(self.section3)

        ### Edit buttons ###
        personal_edit_button_layout = QHBoxLayout()
        self.btn_save_person = QPushButton("Spara")
        self.btn_add_person = QPushButton("Ny")
        self.btn_delete_person = QPushButton("Ta bort")
        personal_edit_button_layout.addWidget(self.btn_save_person)
        personal_edit_button_layout.addWidget(self.btn_add_person)
        personal_edit_button_layout.addStretch()
        personal_edit_button_layout.addWidget(self.btn_delete_person)
        # Button actions
        self.btn_save_person.clicked.connect(self._save_person)
        self.btn_add_person.clicked.connect(self._new_person)
        self.btn_delete_person.clicked.connect(self._delete_person)

        layout.addLayout(personal_edit_button_layout)

        self.setLayout(layout)

        # Signals
        self.section3.person_selected.connect(self._person_changed)
        self.section3.table.selectRow(0)

        self.section1.person_updated.connect(self._person_updated)

    def _person_updated(self, person_id:int | None):
        self.section3.model.refresh()
        self.section3.select_object(person_id)

    def _person_changed(self, person_id:int):
        self.section1.load_person(person_id)
        self.section2.load_person(person_id)

    def _save_person(self):
        self.section1.save_person()

    def _new_person(self):
        self.section3.select_object(None)
        self.section1.new_person()

    def _delete_person(self):
        person = self.section3.selected_object()

        if person is None:
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort person?",
                                      message=f"Är du säker på att du vill ta bort {person.fornamn} {person.efternamn}?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)

        if msg_check_ok:
            personal.delete(self._db, person.id)
            self._person_updated(None)
            self.section1._clear_all()
