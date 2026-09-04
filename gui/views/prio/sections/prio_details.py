from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGroupBox, QGridLayout, QFormLayout, QVBoxLayout, QLineEdit, \
    QCheckBox, QPushButton

from database.connection import Database
from database.crud import priobefattningar, personal
from entities.person import PersonInCombobox
from entities.priobefattningar import Priobefattningar
from gui.views.utils import OrderableList, OrderedItem


class PrioDetails(QWidget):
    position_updated = Signal(int)

    def __init__(self, db: Database):
        super().__init__()
        self._db = db

        layout = QHBoxLayout()

        # PRIO-positions
        prio_group = QGroupBox("PRIO-befattning")
        prio_layout = QVBoxLayout()
        prio_form = QFormLayout()
        prio_button_row = QHBoxLayout()

        self.position_id = QLineEdit()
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
        self.position_id.setText("")
        self.position_name.setText("")
        self.multiple_in_position.setChecked(False)

        self.person_list.set_data([])
