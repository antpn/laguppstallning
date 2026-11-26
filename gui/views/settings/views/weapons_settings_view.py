from PySide6.QtCore import QSignalBlocker
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGroupBox, QVBoxLayout, QLabel, QMessageBox

from database.connection import Database
from database.crud import omr_kassun, platser_kassun
from gui.models.signals import DataEvents
from gui.views.utils import OrderableList, NewEditRemoveButtonRow, MoveItemsButtons, OrderedItem, NewEditDialog, \
    ja_nej_msg_box


class WeaponsSettingsView(QWidget):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__()

        self._db = db
        self._event_handler = event_handler

        layout = QHBoxLayout()

        # Subdivisions
        area_group = QGroupBox("Områden")
        area_layout = QHBoxLayout()
        area_vert_layout = QVBoxLayout()
        area_vert_layout.addWidget(QLabel("Tillgängliga områden"))
        self.area_widget = OrderableList()
        area_vert_layout.addWidget(self.area_widget)
        area_buttons = NewEditRemoveButtonRow()
        area_vert_layout.addLayout(area_buttons)
        area_layout.addLayout(area_vert_layout)
        move_area_buttons = MoveItemsButtons()
        area_layout.addLayout(move_area_buttons)

        area_group.setLayout(area_layout)

        # Positions
        positions_group = QGroupBox("Placering")
        positions_layout = QVBoxLayout()
        positions_layout.addWidget(QLabel("Placeringar i området"))
        self.positions_widget = OrderableList()
        positions_layout.addWidget(self.positions_widget)
        positions_buttons = NewEditRemoveButtonRow()
        positions_layout.addLayout(positions_buttons)

        positions_group.setLayout(positions_layout)

        layout.addWidget(area_group)
        layout.addWidget(positions_group)
        self.setLayout(layout)

        # Signals
        move_area_buttons.btn_up.clicked.connect(self.move_area_up)
        move_area_buttons.btn_down.clicked.connect(self.move_area_down)

        area_buttons.new.clicked.connect(self.add_area)
        area_buttons.edit.clicked.connect(self.edit_area)
        area_buttons.drop.clicked.connect(self.drop_area)
        positions_buttons.new.clicked.connect(self.add_position)
        positions_buttons.edit.clicked.connect(self.edit_position)
        positions_buttons.drop.clicked.connect(self.drop_position)

        self.area_widget.list.selectionModel().selectionChanged.connect(self.get_positions)

        self._event_handler.omr_kassun_change.connect(self.update_area)
        self._event_handler.platser_kassun_changed.connect(self.get_positions)

        # Fill data...
        self.update_area()

    def update_area(self):
        self.get_areas()

    ### MANAGE AREA FUNCTIONS ###
    def get_areas(self):
        """
        Update the unit list with data from the database
        :return: None
        """
        areas_list = omr_kassun.select_all(self._db)
        ordered_items = [OrderedItem(item=u.omrade, id=u.id) for u in areas_list]
        self.area_widget.set_data(ordered_items)

    def add_area(self):
        """
        Add a new unit to the unit list and the database
        :return:
        """
        # Launch a dialog prompt
        new_area = NewEditDialog('Område', None, self).get_value()
        if new_area is None:
            # If the dialog is closed we do nothing
            return
        new_id = omr_kassun.insert_area(self._db, new_area)  # Write to DB
        self._event_handler.omr_kassun_change.emit()
        self.area_widget.select(new_id)  # Select the new item

    def edit_area(self):
        """
        Edit an existing area. Update it in the database and list
        :return: None
        """
        # Get the selected item
        edit_area = self.area_widget.get_selected_item()
        if edit_area is None:
            QMessageBox.information(self, "Inget område valt",
                                    "Välj en område i listan för att redigera.")
            return

        # Launch a dialog prompt to get the new name for the unit
        new_name = NewEditDialog('Område', edit_area.item, self).get_value()

        if new_name is None:
            return  # The dialog was closed or saved with the same value as before

        omr_kassun.update_omrade_name(self._db, edit_area.id, new_name)  # Update the DB
        self._event_handler.omr_kassun_change.emit()
        self.area_widget.select(edit_area.id)  # Select the new item

    def drop_area(self):
        """
        Remove an arae from the database
        :return: None
        """
        # Get the selected unit
        edit_area = self.area_widget.get_selected_item()
        if edit_area is None:
            QMessageBox.information(self, "Inget område valt",
                                    "Välj en område i listan att ta bort.")
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort område?",
                                      message=f"Är du säker på att du vill ta bort {edit_area.item}?\n"
                                              f"Alla vapen kopplade till detta område kommer förlora sin position.\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        omr_kassun.delete_area(self._db, edit_area.id)
        self._event_handler.omr_kassun_change.emit()
        self.get_positions()

    def move_area_up(self):
        edit_area = self.area_widget.get_selected_item()
        if edit_area is None:
            QMessageBox.information(self, "Inget område valt",
                                    "Välj ett område i listan att flytta.")
            return
        omr_kassun.move_up(self._db, edit_area.id)
        self._event_handler.omr_kassun_change.emit()
        self.area_widget.select(edit_area.id)  # Select the new item

    def move_area_down(self):
        edit_area = self.area_widget.get_selected_item()
        if edit_area is None:
            QMessageBox.information(self, "Inget område valt",
                                    "Välj ett område i listan att flytta.")
            return
        omr_kassun.move_down(self._db, edit_area.id)
        self._event_handler.omr_kassun_change.emit()
        self.area_widget.select(edit_area.id)  # Select the new item

    ### MANAGE POSITIONS FUNCTIONS ###
    def get_positions(self):
        area_selection = self.area_widget.get_selected_item()
        position_selection = self.positions_widget.get_selected_item()
        if area_selection is None:
            self.positions_widget.set_data(None)
            return

        platser_list = platser_kassun.select_positions_in_area(self._db, area_selection.id)

        self.positions_widget.set_data(platser_list)

        if position_selection is not None and position_selection.id in [p.id for p in platser_list]:
            self.positions_widget.select(position_selection.id)

    def add_position(self):
        area_id = self.area_widget.get_selected_item().id
        if area_id is None:
            QMessageBox.information(self, "Inget område valt",
                                    "Välj en område i listan att lägga till en placering för.")
            return

        new_position = NewEditDialog('Placering', None, self, validator=QIntValidator()).get_value()
        if new_position is None:
            return
        new_id = platser_kassun.insert_position(self._db, new_position, area_id)

        self._event_handler.platser_kassun_changed.emit()
        self.positions_widget.select(new_id)

    def edit_position(self):
        edit_position = self.positions_widget.get_selected_item()
        if edit_position is None:
            QMessageBox.information(self, "Ingen placering vald",
                                    "Välj en placering i listan att redigera.")
            return

        new_name = NewEditDialog('Placering', edit_position.item, self, validator=QIntValidator()).get_value()

        if new_name is None:
            return

        platser_kassun.update_position(self._db, edit_position.id, new_name)

        self._event_handler.platser_kassun_changed.emit()
        self.positions_widget.select(edit_position.id)

    def drop_position(self):
        """
        Remove an available position from the database. Weapons that have this position will lose it.
        :return: None
        """
        # Get the selected position
        edit_position = self.positions_widget.get_selected_item()
        if edit_position is None:
            QMessageBox.information(self, "Ingen placering vald",
                                    "Välj en placering i listan att ta bort.")
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort placeringen?",
                                      message=f"Är du säker på att du vill ta bort {edit_position.item}?\n"
                                              f"Om ett vapen har denna plats kommer den förlora platsen.\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        platser_kassun.delete_position(self._db, edit_position.id)

        self._event_handler.platser_kassun_changed.emit()
        self.positions_widget.select(edit_position.id)
