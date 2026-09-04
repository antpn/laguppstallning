from PySide6.QtCore import Signal, QSignalBlocker
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QComboBox, QFormLayout, QGroupBox, \
    QPushButton, QLabel, QLayout, QBoxLayout, QGridLayout, QDialog, QLineEdit, QMessageBox

from database.connection import Database
from database.crud import underenheter, plutonsbefattningar, personal
from gui.views.utils import OrderableList, OrderedItem, spara_avbryt_buttons, clean_text, ja_nej_msg_box


class ButtonRow(QBoxLayout):

    def __init__(self):
        super().__init__(QBoxLayout.Direction.LeftToRight)
        self.new = QPushButton("Ny")
        self.edit = QPushButton("Redigera")
        self.drop = QPushButton("Ta bort")
        self.addWidget(self.new)
        self.addWidget(self.edit)
        self.addWidget(self.drop)


class MoveItemsButtons(QBoxLayout):
    def __init__(self):
        super().__init__(QBoxLayout.Direction.TopToBottom)
        self.btn_up = QPushButton("˄")
        self.btn_down = QPushButton("˅")
        self.addStretch()
        self.addWidget(self.btn_up)
        self.addWidget(self.btn_down)
        self.addStretch()


class MoveAddItemsButtons(QBoxLayout):
    def __init__(self):
        super().__init__(QBoxLayout.Direction.TopToBottom)
        self.btn_up = QPushButton("˄")
        self.btn_down = QPushButton("˅")
        self.btn_add = QPushButton("˂")
        self.btn_remove = QPushButton("˃")
        self.addStretch()
        self.addWidget(self.btn_add)
        self.addWidget(self.btn_remove)
        self.addStretch()
        self.addWidget(self.btn_up)
        self.addWidget(self.btn_down)
        self.addStretch()


class NewEditDialog(QDialog):
    def __init__(self, variable: str, default: str | None = None, parent: QWidget | None = None):
        """
        Launch a Modal Dialog box to edit or create a new item
        : variable: Name of the new item
        :param default: The default text to fill the dialog box with.
        """
        super().__init__(parent)
        self.default = default

        self.setWindowTitle(variable)
        # --- Input fields ---
        self.value = QLineEdit()
        self.value.setText(default or "")
        form = QFormLayout()
        form.addRow(variable, self.value)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self._on_accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def get_value(self) -> str | None:
        if self.exec():
            cln_txt = clean_text(self.value.text())
            if cln_txt == self.default:
                # No need to do anything since the output is the same as the input
                return None
            else:
                return clean_text(self.value.text())
        return None  # None = användaren avbröt

    def _on_accept(self):
        if clean_text(self.value.text()) is None:
            QMessageBox.warning(self, "Värde saknas", "Fältet kan inte lämnas tomt.")
            return
        else:
            self.accept()


class PositionsDetails(QWidget):
    position_updated = Signal(int)

    def __init__(self, db: Database):
        super().__init__()
        self._db = db

        layout = QHBoxLayout()

        # Subdivisions
        subdivision_group = QGroupBox("Underenheter")
        subdivision_layout = QHBoxLayout()
        subdivision_vert_layout = QVBoxLayout()
        subdivision_vert_layout.addWidget(QLabel("Tillgängliga underenheter"))
        self.subdivision_widget = OrderableList()
        subdivision_vert_layout.addWidget(self.subdivision_widget)
        unit_buttons = ButtonRow()
        subdivision_vert_layout.addLayout(unit_buttons)
        subdivision_layout.addLayout(subdivision_vert_layout)
        move_unit_buttons = MoveItemsButtons()
        subdivision_layout.addLayout(move_unit_buttons)

        subdivision_group.setLayout(subdivision_layout)

        # Positions
        positions_group = QGroupBox("Befattningar")
        positions_layout = QGridLayout()
        positions_layout.addWidget(QLabel("Befattningar i enhet"), 0, 0)
        self.positions_widget = OrderableList()
        positions_layout.addWidget(self.positions_widget, 1, 0)

        move_positions_buttons = MoveAddItemsButtons()
        positions_layout.addLayout(move_positions_buttons, 1, 1)

        positions_layout.addWidget(QLabel("Tillgängliga befattningar"), 0, 2)
        self.available_positions_widget = OrderableList()
        positions_layout.addWidget(self.available_positions_widget, 1, 2)
        positions_buttons = ButtonRow()
        positions_layout.addLayout(positions_buttons, 2, 2)

        positions_group.setLayout(positions_layout)

        # Person
        person_group = QGroupBox("Person")
        person_layout = QVBoxLayout()
        p_row = QHBoxLayout()
        self.person = QComboBox()
        p_row.addWidget(QLabel("Person"))
        p_row.addWidget(self.person)

        p_button_row = QHBoxLayout()
        self.p_button_save = QPushButton("Spara")
        self.p_button_reset = QPushButton("Återställ")
        p_button_row.addWidget(self.p_button_save)
        p_button_row.addStretch()
        p_button_row.addWidget(self.p_button_reset)

        person_layout.addStretch()
        person_layout.addLayout(p_row)
        person_layout.addStretch()
        person_layout.addLayout(p_button_row)

        person_group.setLayout(person_layout)

        self.current_person: int|None = None  # id for the current selected person. Used for resetting

        layout.addWidget(subdivision_group)
        layout.addWidget(positions_group)
        layout.addWidget(person_group)
        self.setLayout(layout)

        # Signals
        move_unit_buttons.btn_up.clicked.connect(self.subdivision_widget.move_up)
        move_unit_buttons.btn_down.clicked.connect(self.subdivision_widget.move_down)
        move_positions_buttons.btn_up.clicked.connect(self.positions_widget.move_up)
        move_positions_buttons.btn_down.clicked.connect(self.positions_widget.move_down)
        move_positions_buttons.btn_add.clicked.connect(self.add_position_in_unit)
        move_positions_buttons.btn_remove.clicked.connect(self.remove_position_from_unit)
        unit_buttons.new.clicked.connect(self.add_unit)
        unit_buttons.edit.clicked.connect(self.edit_unit)
        unit_buttons.drop.clicked.connect(self.drop_unit)
        positions_buttons.new.clicked.connect(self.add_position)
        positions_buttons.edit.clicked.connect(self.edit_position)
        positions_buttons.drop.clicked.connect(self.drop_position)

        self.subdivision_widget.order_changed.connect(self.update_unit_order)
        self.subdivision_widget.list.selectionModel().selectionChanged.connect(self.unit_selection_changed)

        self.positions_widget.order_changed.connect(self.update_position_order)
        self.positions_widget.list.selectionModel().selectionChanged.connect(self.position_selection_change)

        self.available_positions_widget.list.selectionModel().selectionChanged.connect(
            self.avail_position_selection_change)

        self.p_button_save.clicked.connect(self._save_person)
        self.p_button_reset.clicked.connect(self._reset_person)

        # Fill data...
        self.update_data()

    def update_data(self):
        self.get_units()
        self.set_available_positions()

    def update_selection(self, unit:int|None = None, position:int|None = None):
        """
        Update the selected unit and position.
        :param unit: The id for the unit to select
        :param position: The id for the row in plutonsbefattningar_personal to select the position at.
        :return: None
        """
        self.subdivision_widget.select(unit)
        self.positions_widget.select(position)

    ### MANAGE UNIT FUNCTIONS ###
    def get_units(self):
        """
        Update the unit list with data from the database
        :return: None
        """
        subunits_list = underenheter.select_all(self._db)
        ordered_items = [OrderedItem(item=u.enhet, id=u.id) for u in subunits_list]
        self.subdivision_widget.set_data(ordered_items)

    def add_unit(self):
        """
        Add a new unit to the unit list and the database
        :return:
        """
        # Launch a dialog prompt
        new_unit = NewEditDialog('Underenhet', None, self).get_value()
        if new_unit is None:
            # If the dialog is closed we do nothing
            return
        new_id = underenheter.insert_enhet(self._db, new_unit)  # Write to DB
        self.get_units()  # Update the list
        self.subdivision_widget.select(new_id)  # Select the new item

    def edit_unit(self):
        """
        Edit an existing unit. Update it in the database and list
        :return: None
        """
        # Get the selected item
        edit_unit = self.subdivision_widget.get_selected_item()
        if edit_unit is None:
            return  # If none is selected we do nothing

        # Launch a dialog prompt to get the new name for the unit
        new_name = NewEditDialog('Underenhet', edit_unit.item, self).get_value()

        if new_name is None:
            return  # The dialog was closed or saved with the same value as before

        underenheter.update_enhet_name(self._db, edit_unit.id, new_name)  # Update the DB
        self.get_units()  # Update the list
        self.subdivision_widget.select(edit_unit.id)  # Select the same unit as before
        self.position_updated.emit(1)

    def drop_unit(self):
        """
        Remove a subunit from the database
        :return: None
        """
        # Get the selected unit
        edit_unit = self.subdivision_widget.get_selected_item()
        if edit_unit is None:
            # Do nothing of None is selected
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort underenhet?",
                                      message=f"Är du säker på att du vill ta bort {edit_unit.item}?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        underenheter.delete_unit(self._db, edit_unit.id)
        self.get_units()
        self.subdivision_widget.select(None)
        self.position_updated.emit(1)


    def update_unit_order(self):
        """
        Update the order of the units in the database
        :return: None
        """
        edit_unit = self.subdivision_widget.get_selected_item()
        unit_id = None if edit_unit is None else edit_unit.id
        changed_units = [i for i in self.subdivision_widget.get_changed_ordered_items()]
        underenheter.update_sort_order(self._db, changed_units)
        self.get_units()
        self.subdivision_widget.select(unit_id)
        self.position_updated.emit(1)

    def unit_selection_changed(self):
        selected_unit = self.subdivision_widget.get_selected_item()
        unit_id = None if selected_unit is None else selected_unit.id
        self.set_positions_in_unit(unit_id)

    ### MANAGE POSITION FUNCTIONS ###

    def position_selection_change(self):
        """
        The position selection have changed
        :return: None
        """
        selected_position = self.positions_widget.get_selected_item()  # Get the new selected item
        self.update_person_selection(selected_position)  # Update the person selection
        if selected_position is not None:
            with QSignalBlocker(self.available_positions_widget.list.selectionModel()):
                self.available_positions_widget.select(None)

    def set_positions_in_unit(self, unit_id: int | None):
        """
        Update the positions list with the positions for the unit in fokus.
        :param unit_id: The id of the unit to get positions for.
        :return: None
        """
        positions_list = plutonsbefattningar.select_positions_in_unit(self._db, unit_id)
        ordered_items = [OrderedItem(item=u.befattning, id=u.id) for u in positions_list]
        self.positions_widget.set_data(ordered_items)

    def update_position_order(self):
        edit_unit = self.subdivision_widget.get_selected_item()
        unit_id = None if edit_unit is None else edit_unit.id
        edit_position = self.positions_widget.get_selected_item()
        positon_id = None if edit_position is None else edit_position.id
        changed_positions = [i for i in self.positions_widget.get_changed_ordered_items()]
        plutonsbefattningar.update_sort_order(self._db, new_positions=changed_positions)
        self.set_positions_in_unit(unit_id)
        self.positions_widget.select(positon_id)
        self.position_updated.emit(1)

    def add_position_in_unit(self):
        position = self.available_positions_widget.get_selected_item()
        unit = self.subdivision_widget.get_selected_item()
        if position is None or unit is None:
            return

        new_id = plutonsbefattningar.insert_position_to_unit(self._db, position.id, unit.id)
        self.set_positions_in_unit(unit.id)
        self.positions_widget.select(new_id)
        self.position_updated.emit(1)

    def remove_position_from_unit(self):
        position = self.positions_widget.get_selected_item()
        unit = self.subdivision_widget.get_selected_item()
        if position is None or unit is None:
            return

        position = plutonsbefattningar.remove_position_from_unit(self._db, position.id)
        self.set_positions_in_unit(unit.id)
        self.available_positions_widget.select(position)
        self.position_updated.emit(1)

    ### MANAGE AVAILABLE POSITIONS FUNCTIONS ###

    def avail_position_selection_change(self):
        selected_available_positions = self.available_positions_widget.get_selected_item()
        if selected_available_positions is not None:
            with QSignalBlocker(self.positions_widget.list.selectionModel()):
                self.positions_widget.select(None)

    def set_available_positions(self):
        positions_list = plutonsbefattningar.select_available_positions(self._db)
        ordered_items = [OrderedItem(item=u.befattning, id=u.id) for u in positions_list]
        self.available_positions_widget.set_data(ordered_items)

    def add_position(self):
        new_position = NewEditDialog('Befattning', None, self).get_value()
        if new_position is None:
            return
        new_id = plutonsbefattningar.insert_position(self._db, new_position)
        self.set_available_positions()
        self.available_positions_widget.select(new_id)

    def edit_position(self):
        edit_position = self.available_positions_widget.get_selected_item()
        if edit_position is None:
            return

        new_name = NewEditDialog('Befattning', edit_position.item, self).get_value()

        if new_name is None:
            return

        plutonsbefattningar.update_position(self._db, edit_position.id, new_name)
        self.set_available_positions()
        self.available_positions_widget.select(edit_position.id)
        # Update the positions list also, since it can have been affected.
        unit = self.subdivision_widget.get_selected_item()
        unit_id = None if unit is None else unit.id
        self.set_positions_in_unit(unit_id)
        self.position_updated.emit(1)

    def drop_position(self):
        """
        Remove an available position from the database. Persons that have this position will loose it.
        :return: None
        """
        # Get the selected position
        edit_position = self.available_positions_widget.get_selected_item()
        if edit_position is None:
            # Do nothing of None is selected
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort befattning?",
                                      message=f"Är du säker på att du vill ta bort {edit_position.item}?\n"
                                              f"Personer som har denna befattning kommer tappa sin befattning.\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        plutonsbefattningar.delete_avail_position(self._db, edit_position.id)
        self.set_available_positions()
        self.available_positions_widget.select(None)
        # Update the positions list also, since it can have been affected.
        unit = self.subdivision_widget.get_selected_item()
        unit_id = None if unit is None else unit.id
        self.set_positions_in_unit(unit_id)
        self.position_updated.emit(1)

    ### MANAGE PERSONS IN POSITION FUNCTIONS ###

    def update_person_selection(self, selected_position: OrderedItem | None):
        """
        Update the combobox person based on the selected position.
        W always update the whole list since it can have been changed in another window.
        :param selected_position: A tuple with the position_id and name, or None if no position is selected.
        :return: None
        """

        self.person.clear()  # Empty the list

        if selected_position is None:
            # Leave the list empty if no position is selected
            return

        self.person.addItem("")  # Add an empty option
        # Fill the list...
        for p in personal.get_personal_list(self._db):
            self.person.addItem(p.name, p.id)

        # Get the person fot that position...
        person_id = plutonsbefattningar.get_person_in_position(self._db, selected_position.id)  #...from DB
        person_index = self.person.findData(person_id)  # Fint the matching id in the Combobox list
        self.person.setCurrentIndex(person_index)  # Update the selection
        self.current_person = person_id

    def _save_person(self):
        selected_position = self.positions_widget.get_selected_item()
        if selected_position is None:
            return
        position_id = selected_position.id
        selected_person = self.person.currentText()
        selected_person_id = self.person.currentData()
        # Check that the person does not have another position. If so it will be overwritten.
        if selected_person_id is not None:
            current_position = plutonsbefattningar.get_position_for_person(self._db, selected_person_id)
            if current_position is not None:
                check = ja_nej_msg_box(parent=self,
                                       title="Ändra befattning?",
                                       message=f"{selected_person} har redan befattningen {current_position.befattning}.\n"
                                               f"Vill du ändra det?",
                                       icon=QMessageBox.Icon.Warning,
                                       default=False)
                if not check:
                    return

        plutonsbefattningar.update_person_in_position(self._db, selected_person_id, position_id)
        self.current_person = selected_person_id

        self.position_updated.emit(1)

    def _reset_person(self):
        """
        Reset the person to the one stored in the database.
        :return:
        """
        person_index = self.person.findData(self.current_person)  # Fint the matching id in the Combobox list
        self.person.setCurrentIndex(person_index)  # Update the selection