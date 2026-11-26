from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGroupBox, QVBoxLayout, QLabel, QGridLayout, QMessageBox, QDialog, \
    QLineEdit, QComboBox, QFormLayout

from database.connection import Database
from database.crud import underenheter, plutonsbefattningar_personal, plutonsbefattningar, plutonsbefattning_type
from entities.plutonsbefattningar import Plutonsbefattningar
from gui.models.signals import DataEvents
from gui.views.utils import OrderableList, NewEditRemoveButtonRow, MoveItemsButtons, MoveAddItemsButtons, OrderedItem, \
    NewEditDialog, ja_nej_msg_box, spara_avbryt_buttons, clean_text


class PlatoonSettingsView(QWidget):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__()

        self._db = db
        self._event_handler = event_handler

        layout = QHBoxLayout()

        # Subdivisions
        subdivision_group = QGroupBox("Underenheter")
        subdivision_layout = QHBoxLayout()
        subdivision_vert_layout = QVBoxLayout()
        subdivision_vert_layout.addWidget(QLabel("Tillgängliga underenheter"))
        self.subdivision_widget = OrderableList()
        subdivision_vert_layout.addWidget(self.subdivision_widget)
        unit_buttons = NewEditRemoveButtonRow()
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
        positions_buttons = NewEditRemoveButtonRow()
        positions_layout.addLayout(positions_buttons, 2, 2)

        positions_group.setLayout(positions_layout)

        layout.addWidget(subdivision_group)
        layout.addWidget(positions_group)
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
        self.subdivision_widget.list.selectionModel().selectionChanged.connect(self.set_positions_in_unit)

        self.positions_widget.order_changed.connect(self.update_position_order)
        self.positions_widget.list.selectionModel().selectionChanged.connect(self.position_selection_change)

        self.available_positions_widget.list.selectionModel().selectionChanged.connect(
            self.avail_position_selection_change)

        self._event_handler.plutonsbefattningar_changed.connect(self.plutonsbefattningar_changed)
        self._event_handler.plutonsbefattningar_personal_changed.connect(self.set_positions_in_unit)
        self._event_handler.underenheter_changed.connect(self.get_units)

        # Fill data...
        self.update_data()

    def update_data(self):
        self.get_units()
        self.set_available_positions()

    def plutonsbefattningar_changed(self):
        self.set_available_positions()
        self.set_positions_in_unit()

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
        self._event_handler.underenheter_changed.emit()  # Update the list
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
        self._event_handler.underenheter_changed.emit()  # Update the list
        self.subdivision_widget.select(edit_unit.id)  # Select the same unit as before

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
        self._event_handler.underenheter_changed.emit()  # Update the list
        self.subdivision_widget.select(None)


    def update_unit_order(self):
        """
        Update the order of the units in the database
        :return: None
        """
        edit_unit = self.subdivision_widget.get_selected_item()
        unit_id = None if edit_unit is None else edit_unit.id
        changed_units = [i for i in self.subdivision_widget.get_changed_ordered_items()]
        underenheter.update_sort_order(self._db, changed_units)
        self._event_handler.underenheter_changed.emit()  # Update the list
        self.subdivision_widget.select(unit_id)

    ### MANAGE POSITION FUNCTIONS ###

    def position_selection_change(self):
        """
        The position selection have changed
        :return: None
        """
        selected_position = self.positions_widget.get_selected_item()  # Get the new selected item
        if selected_position is not None:
            with QSignalBlocker(self.available_positions_widget.list.selectionModel()):
                self.available_positions_widget.select(None)

    def set_positions_in_unit(self):
        """
        Update the positions list with the positions for the unit in fokus.
        :return: None
        """
        current_unit_id = self.subdivision_widget.get_selected_item().id
        if current_unit_id is not None:
            positions_list = plutonsbefattningar_personal.select_positions_in_unit(self._db, current_unit_id)
            ordered_items = [OrderedItem(item=u.befattning, id=u.id) for u in positions_list]
        else:
            ordered_items = []
        self.positions_widget.set_data(ordered_items)

    def update_position_order(self):
        edit_position = self.positions_widget.get_selected_item()
        positon_id = None if edit_position is None else edit_position.id
        changed_positions = [i for i in self.positions_widget.get_changed_ordered_items()]
        plutonsbefattningar_personal.update_sort_order(self._db, new_positions=changed_positions)
        self._event_handler.plutonsbefattningar_personal_changed.emit()  # Update the list
        self.positions_widget.select(positon_id)

    def add_position_in_unit(self):
        position = self.available_positions_widget.get_selected_item()
        unit = self.subdivision_widget.get_selected_item()
        if position is None or unit is None:
            return

        new_id = plutonsbefattningar_personal.insert_position_to_unit(self._db, position.id, unit.id)
        self._event_handler.plutonsbefattningar_personal_changed.emit()  # Update the list
        self.positions_widget.select(new_id)

    def remove_position_from_unit(self):
        position = self.positions_widget.get_selected_item()
        unit = self.subdivision_widget.get_selected_item()
        if position is None or unit is None:
            return

        position = plutonsbefattningar_personal.remove_position_from_unit(self._db, position.id)
        self._event_handler.plutonsbefattningar_personal_changed.emit()  # Update the list
        self.available_positions_widget.select(position)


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
        new_id = EditPositionDialog(self._db, self._event_handler, None, self).get_value()
        if new_id is not None:
            self.positions_widget.select(new_id)

    def edit_position(self):
        selection = self.available_positions_widget.get_selected_item()
        if selection.id is None:
            return

        edited_id = EditPositionDialog(self._db, self._event_handler, selection.id, self).get_value()
        if edited_id is not None:
            self.positions_widget.select(edited_id)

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
        self.available_positions_widget.select(None)
        self._event_handler.plutonsbefattningar_changed.emit()  # Update the list


class EditPositionDialog(QDialog):
    def __init__(self, db: Database, event_handler: DataEvents, position_id: int | None = None,
                 parent: QWidget | None = None):
        super().__init__(parent=parent)
        if position_id is None:
            self.setWindowTitle("Lägg till befattning")
        else:
            self.setWindowTitle("Redigera befattning")

        self._position_id = position_id
        self._db = db
        self._event_handler = event_handler
        self.sort_order = None

        self.position_text = QLineEdit()
        self.position_type = QComboBox()

        layout = QVBoxLayout()

        form_layout = QFormLayout()
        form_layout.addRow("Befattning", self.position_text)
        form_layout.addRow("Befattningstyp", self.position_type)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self.accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout.addLayout(form_layout)
        layout.addWidget(buttons)

        self.setLayout(layout)
        self._set_data()

    def get_value(self):
        if self.exec():
            _id = self._saved_button_clicked()
            self._event_handler.plutonsbefattningar_changed.emit()
            return _id
        return None  # None = användaren avbröt

    def _set_data(self):
        pass
        if self._position_id is None:
            return
        data = plutonsbefattningar.select_position(self._db, self._position_id)
        type_list = plutonsbefattning_type.select_types(self._db)

        self.position_text.setText(str(data.befattning) or "")

        self.position_type.addItem("", None)
        for _type in type_list:
            self.position_type.addItem(_type.type, _type.id)

        vpn_pos_index = self.position_type.findData(data.type_id)
        self.position_type.setCurrentIndex(vpn_pos_index)

    def _saved_button_clicked(self) -> int:

        data = self._get_data_entity()

        if data.id is None:
            return plutonsbefattningar.insert_position(self._db, data)
        else:
            plutonsbefattningar.update_position(self._db, data)
            return self._position_id


    def _get_data_entity(self) -> Plutonsbefattningar:
        entity = Plutonsbefattningar(
            id = self._position_id,
            befattning = clean_text(self.position_text.text()),
            type_id=self.position_type.currentData(),
        )
        return entity