from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSizePolicy, QMessageBox, QLabel, \
    QLineEdit

from database.connection import Database
from database.crud import personal
from entities.person import PersonalShortView
from ..modals.personal import PersonalDialog
from ..utils import ja_nej_msg_box, BaseTable
from ...models.personal import PersonalOverViewModel
from ...models.signals import DataEvents


class PersonalWindow(QWidget):
    def __init__(self, db: Database, event: DataEvents):
        super().__init__()

        self._db = db
        self._events = event
        self.personal_table = PersonalTabell(db, event)

        # Sätt ihop: splitter överst, knapprad under
        layout = QVBoxLayout()

        layout.addWidget(self.personal_table)

        ### Edit buttons ###
        personal_edit_button_layout = QHBoxLayout()
        btn_add_person = QPushButton("Ny")
        btn_edit_person = QPushButton("Redigera")
        btn_delete_person = QPushButton("Ta bort")
        personal_edit_button_layout.addWidget(btn_add_person)
        personal_edit_button_layout.addWidget(btn_edit_person)
        personal_edit_button_layout.addStretch()
        personal_edit_button_layout.addWidget(btn_delete_person)
        # Button actions
        btn_add_person.clicked.connect(self._new_person)
        btn_edit_person.clicked.connect(self._edit_person)
        btn_delete_person.clicked.connect(self._delete_person)
        self.personal_table.table.doubleClicked.connect(self._edit_person)

        layout.addLayout(personal_edit_button_layout)

        self.setLayout(layout)

    def _new_person(self):
        new_id = PersonalDialog(self._db, self._events, None).get_value()
        self.personal_table.select_object(new_id)

    def _edit_person(self):
        person = self.personal_table.selected_object()
        if person is None:
            QMessageBox.information(self, "Ingen person vald",
                                    "Välj en person i listan för att redigera.")
            return
        PersonalDialog(self._db, self._events, person.id).get_value()

    def _delete_person(self):
        person = self.personal_table.selected_object()

        if person is None:
            QMessageBox.information(self, "Ingen person vald",
                                    "Välj en person i listan för att radera.")
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort person?",
                                      message=f"Är du säker på att du vill ta bort {person.fornamn} {person.efternamn}?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)

        if msg_check_ok:
            personal.delete(self._db, person.id)
            self._events.personal_changed.emit()
            self.personal_table.select_object(None)


class PersonalTabell(BaseTable[PersonalShortView, PersonalOverViewModel]):

    def __init__(self, db: Database, event: DataEvents):
        super().__init__(PersonalOverViewModel(db, event))
