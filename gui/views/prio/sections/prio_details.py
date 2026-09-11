from PySide6.QtCore import Signal
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGroupBox, QGridLayout, QFormLayout, QVBoxLayout, QLineEdit, \
    QCheckBox, QPushButton, QMessageBox, QDialog, QComboBox

from database.connection import Database
from database.crud import priobefattningar, personal
from entities.person import PersonInCombobox
from entities.priobefattningar import Priobefattningar
from gui.views.utils import OrderableList, OrderedItem, clean_text, ja_nej_msg_box, spara_avbryt_buttons


class PrioDetails(QWidget):
    position_updated = Signal(int) # Signals the id of the updated position. -1 if it's removed.

    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        self.new_position:bool = False
        self.prio_position:Priobefattningar|None  = None

        layout = QHBoxLayout()

        # PRIO-positions
        prio_group = QGroupBox("PRIO-befattning")
        prio_layout = QVBoxLayout()
        prio_form = QFormLayout()
        prio_button_row = QHBoxLayout()

        self.position_id = QLineEdit()
        self.position_id.setValidator(QIntValidator())
        self.position_name = QLineEdit()
        self.multiple_in_position = QCheckBox()

        self.save_button = QPushButton("Spara")
        self.new_button = QPushButton("Ny befattning")
        self.remove_button = QPushButton("Ta bort")

        prio_form.addRow("Befattnings-ID", self.position_id)
        prio_form.addRow("Befattning", self.position_name)
        prio_form.addRow("Flera i befattning OK", self.multiple_in_position)

        prio_button_row.addWidget(self.save_button)
        prio_button_row.addWidget(self.new_button)
        prio_button_row.addStretch()
        prio_button_row.addWidget(self.remove_button)

        prio_layout.addLayout(prio_form)
        prio_layout.addStretch()
        prio_layout.addLayout(prio_button_row)
        prio_group.setLayout(prio_layout)

        layout.addWidget(prio_group)

        # Persons in position
        person_group = QGroupBox("Personer i befattning")
        person_layout = QVBoxLayout()
        person_button_row = QHBoxLayout()

        self.person_list = OrderableList()

        self.add_person_button = QPushButton("Lägg till")
        self.remove_person_button = QPushButton("Ta bort")

        person_button_row.addWidget(self.add_person_button)
        person_button_row.addWidget(self.remove_person_button)

        person_layout.addWidget(self.person_list)
        person_layout.addStretch()
        person_layout.addLayout(person_button_row)

        person_group.setLayout(person_layout)

        layout.addWidget(person_group)

        self.setLayout(layout)

        self.new_button.clicked.connect(self.new_position_clicked)
        self.save_button.clicked.connect(self.saved_button_clicked)
        self.remove_button.clicked.connect(self.remove_button_clicked)
        self.add_person_button.clicked.connect(self.add_person_button_clicked)
        self.remove_person_button.clicked.connect(self.remove_person_button_clicked)

    def update_selection(self, position_id: int|None = None) -> None:
        """
        Set the data in this detail view, based on the id from the priobefattningar table
        :param position_id: The id of the priobefattningar table, or None to clear the data.
        :return: None
        """
        if position_id is None:
            self._clear_data()
            return

        position_data = priobefattningar.select_priobefattning(self._db, position_id)

        if position_data is None:
            self._clear_data()
            return

        persons_in_position = personal.select_persons_in_prio_position(self._db, position_id)

        self._set_data(position_data, persons_in_position)

    def _set_data(self, data:Priobefattningar, persons_in_position: list[PersonInCombobox]):
        """
        Fill the form with data from a Priobefattningar instance
        :param data: A Priobefattningar instance
        :return: None
        """
        self.new_position = False
        self.prio_position = data
        self.position_id.setText(str(data.befattnings_id) or "")
        self.position_name.setText(data.befattning or "")
        if data.flera_ok==0:
            self.multiple_in_position.setChecked(False)
        else:
            self.multiple_in_position.setChecked(True)

        self.person_list.set_data([OrderedItem(item=p.name, id=p.id) for p in persons_in_position])

    def _clear_data(self):
        """
        Clear the form
        :return: None
        """
        self.prio_position = None
        self.position_id.setText("")
        self.position_name.setText("")
        self.multiple_in_position.setChecked(False)

        self.person_list.set_data([])

    def _get_data_entity(self) -> Priobefattningar:

        entity = Priobefattningar(
            id = self.prio_position.id if self.prio_position is not None else None,
            befattnings_id = int(clean_text(self.position_id.text())),
            befattning=clean_text(self.position_name.text()),
            flera_ok = int(self.multiple_in_position.isChecked())
        )
        return entity

    def new_position_clicked(self):
        self.new_position = True
        self._clear_data()

    def saved_button_clicked(self):
        new_position = self._get_data_entity()
        if self.new_position:
            new_id = priobefattningar.insert_position(self._db, new_position)
            new_position.id=new_id
            self.prio_position = new_position
        else:
            if self.prio_position is None:
                # There is no position to update
                return
            if new_position.flera_ok == 0:
                # Check if there is more than one person in that position, send a warning and clean up if so
                if len(self.person_list.data) > 1:
                    _continue = ja_nej_msg_box(parent=self, title="För måna personer i befattning",
                                               message="Din ändring innebär att det bara får finnas maximalt en person "
                                                       "i denna befattning. Alla personers kopplingar till denna "
                                                       "befattning kommer tas bort om du fortsätter.\n"
                                                       "Vill du fortsätta?",
                                               icon=QMessageBox.Icon.Warning)
                    if not _continue:
                        return

                    personal.clear_prio_position(self._db, self.prio_position.id)

            priobefattningar.update_position(self._db, new_position)

        self.position_updated.emit(new_position.id)

        self.new_position = False

    def remove_button_clicked(self):
        if self.new_position:
            return
        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort priobefattning?",
                                      message=f"Är du säker på att du vill ta bort befattningen?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        priobefattningar.delete_position(self._db, self.prio_position.id)
        self.prio_position=None
        self._clear_data()
        self.position_updated.emit(-1)

    def add_person_button_clicked(self):
        if self.prio_position.flera_ok == 0 and len(self.person_list.data) > 0:
            _continue = ja_nej_msg_box(parent=self, title="Fortsätt?",
                                       message="Befattningen godkänner bara en person på raden.\n"
                                               "Lägger du till en ny person kommer befintlig att tas bort.\n"
                                               "Vill du fortsätta?",
                                       icon=QMessageBox.Icon.Information,
                                       )
            if not _continue:
                return

        dialog = AddPersonDialog(self._db, self.prio_position)
        if dialog.exec():  # True om användaren tryckte OK
            self.update_selection(self.prio_position.id)

    def remove_person_button_clicked(self):
        selected_person = self.person_list.get_selected_item()
        if selected_person is None:
            return

        _continue = ja_nej_msg_box(parent=self, title="Ta bort person?",
                                  message=f"Är du säler på att du vill du ta bort {selected_person.item} "
                                          f"från {self.prio_position.befattning}?\n"
                                          "Åtgärnden kan inte ångras",
                                  icon=QMessageBox.Icon.Warning,
                                  )
        if not _continue:
            return
        personal.update_prio_position(self._db, selected_person.id, None)
        self.update_selection(self.prio_position.id)

class AddPersonDialog(QDialog):
    def __init__(self, db: Database, prio_befattning: Priobefattningar):
        super().__init__()
        self._db = db
        self.prio_befattning = prio_befattning

        self.setWindowTitle("Person")
        self.person = QComboBox()
        form = QFormLayout()
        form.addRow("Person", self.person)

        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self._on_accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

        self.load_persons()

    def load_persons(self):
        persons = personal.select_personal_not_in_prio_position(self._db, self.prio_befattning.id)
        for person in persons:
            self.person.addItem(person.name, person.id)

    def _on_accept(self):
        # First check if that person already has a PRIO position
        person_id = self.person.currentData()
        person_name = self.person.currentText()
        position = priobefattningar.get_prio_position_for_person(self._db, person_id)

        if position is not None:
            _continue = ja_nej_msg_box(parent=self, title="Ändra befattning?",
                                       message=f"{person_name} har redan befattningen {position.befattning}.\n"
                                               f"Vill du ändra den till {self.prio_befattning.befattning}?",
                                       icon=QMessageBox.Icon.Information
                                       )
            if not _continue:
                return

        # It is okay to update the position.
        # First remove any persons in that position, if it only accepts a single person in that position
        if self.prio_befattning.flera_ok == 0:
            personal.clear_prio_position(self._db, self.prio_befattning.id)

        personal.update_prio_position(self._db, person_id, self.prio_befattning.id)
        self.accept()

