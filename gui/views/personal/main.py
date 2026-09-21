from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSizePolicy, QMessageBox, QLabel, \
    QLineEdit

from database.connection import Database
from database.crud import personal
from entities.person import PersonalShortView
from ..modals.personal import PersonDetails, PersonalRelations, PersonalDialog
from ..utils import ja_nej_msg_box, BaseTable
from ...models.personal import PersonalOverViewModel


class PersonalWindow(QWidget):
    def __init__(self, db):
        super().__init__()

        self._db = db
        self.personal_table = PersonalTabell(db)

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

        layout.addLayout(personal_edit_button_layout)

        self.setLayout(layout)

    def _person_updated(self, person_id:int | None):
        self.personal_table.model.refresh()
        self.personal_table.select_object(person_id)

    def _new_person(self):
        new_id = PersonalDialog(self._db, None).get_value()
        self._person_updated(new_id)

    def _edit_person(self):
        person = self.personal_table.selected_object()
        if person is None:
            return
        edited_id = PersonalDialog(self._db, person.id).get_value()
        if edited_id is not None:
            self._person_updated(edited_id)


    def _delete_person(self):
        person = self.personal_table.selected_object()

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


class PersonalTabell(BaseTable[PersonalShortView, PersonalOverViewModel]):
    person_selected = Signal(int)

    def __init__(self, db: Database):
        super().__init__(PersonalOverViewModel(db))

        # Filter
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filtrera...")
        self.proxy.setFilterKeyColumn(-1)  # -1 = filtrera över alla kolumner
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self._layout.insertWidget(0, self.search)  # lägg överst, ovanför tabellen

        # Signal change in selection
        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)

    def _on_selection_changed(self, selected, deselected):
        person = self.selected_object()
        if person is None:
            return
        print(f"{person.fornamn} {person.efternamn} vald.")
        self.person_selected.emit(person.id)
