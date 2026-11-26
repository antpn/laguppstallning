from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGroupBox, QVBoxLayout, QLabel, QGridLayout, QMessageBox

from database.connection import Database
from database.crud import underenheter, plutonsbefattningar_personal, plutonsbefattningar, plutonsbefattning_type
from gui.models.signals import DataEvents
from gui.views.utils import OrderableList, NewEditRemoveButtonRow, MoveItemsButtons, MoveAddItemsButtons, OrderedItem, \
    NewEditDialog, ja_nej_msg_box


class PlatoonTypeSettingsView(QWidget):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__()

        self._db = db
        self._event_handler = event_handler

        layout = QHBoxLayout()

        # Subdivisions
        type_group = QGroupBox("Befattningstyper")
        group_layout = QHBoxLayout()
        group_vert_layout = QVBoxLayout()
        self.type_list_widget = OrderableList()
        group_vert_layout.addWidget(self.type_list_widget)
        edit_buttons = NewEditRemoveButtonRow()
        group_vert_layout.addLayout(edit_buttons)
        group_layout.addLayout(group_vert_layout)
        move_buttons = MoveItemsButtons()
        group_layout.addLayout(move_buttons)

        type_group.setLayout(group_layout)

        layout.addWidget(type_group)
        self.setLayout(layout)

        # Signals
        move_buttons.btn_up.clicked.connect(self._move_type_up)
        move_buttons.btn_down.clicked.connect(self._move_type_down)
        edit_buttons.new.clicked.connect(self._add_type)
        edit_buttons.edit.clicked.connect(self._edit_type)
        edit_buttons.drop.clicked.connect(self._drop_type)

        # Fill data...
        self.update_data()

        self._event_handler.plutonsbefattningar_type_changed.connect(self.update_data)

    def update_data(self):
        available_types = plutonsbefattning_type.select_types(self._db)
        ordered_items = [OrderedItem(item=t.type, id=t.id) for t in available_types]
        self.type_list_widget.set_data(ordered_items)

    def _add_type(self):
        """
        Add a new type to the plutonsbefattning_type list and the database
        :return:
        """
        # Launch a dialog prompt
        new_type = NewEditDialog('Befattningstyp', None, self).get_value()
        if new_type is None:
            # If the dialog is closed we do nothing
            return
        new_id = plutonsbefattning_type.insert_type(self._db, new_type)  # Write to DB
        self._event_handler.plutonsbefattningar_type_changed.emit()
        self.type_list_widget.select(new_id)  # Select the new item

    def _edit_type(self):
        """
        Edit an existing type. Update it in the database and list
        :return: None
        """
        # Get the selected item
        edit_type = self.type_list_widget.get_selected_item()
        if edit_type is None:
            QMessageBox.information(self, "Ingen typ vald",
                                    "Välj en typ i listan för att redigera.")
            return

        # Launch a dialog prompt to get the new name for the unit
        new_name = NewEditDialog('Befattningstyp', edit_type.item, self).get_value()

        if new_name is None:
            return  # The dialog was closed or saved with the same value as before

        plutonsbefattning_type.update_type_name(self._db, edit_type.id, new_name)  # Update the DB
        self._event_handler.plutonsbefattningar_type_changed.emit()
        self.type_list_widget.select(edit_type.id)  # Select the new item

    def _drop_type(self):
        """
        Remove a type from the database
        :return: None
        """
        # Get the selected unit
        edit_type = self.type_list_widget.get_selected_item()
        if edit_type is None:
            QMessageBox.information(self, "Ingen typ vald",
                                    "Välj en befattningstyp i listan att ta bort.")
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort typ?",
                                      message=f"Är du säker på att du vill ta bort {edit_type.item}?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        plutonsbefattning_type.delete_area(self._db, edit_type.id)
        self._event_handler.plutonsbefattningar_type_changed.emit()
        self.type_list_widget.select(None)

    def _move_type_up(self):
        edit_type = self.type_list_widget.get_selected_item()
        if edit_type is None:
            QMessageBox.information(self, "Ingen typ vald",
                                    "Välj en befattningstyp i listan att flytta.")
            return
        plutonsbefattning_type.move_up(self._db, edit_type.id)
        self._event_handler.plutonsbefattningar_type_changed.emit()
        self.type_list_widget.select(edit_type.id)  # Select the new item

    def _move_type_down(self):
        edit_type = self.type_list_widget.get_selected_item()
        if edit_type is None:
            QMessageBox.information(self, "Ingen typ vald",
                                    "Välj en befattningstyp i listan att flytta.")
            return
        plutonsbefattning_type.move_down(self._db, edit_type.id)
        self._event_handler.plutonsbefattningar_type_changed.emit()
        self.type_list_widget.select(edit_type.id)  # Select the new item
