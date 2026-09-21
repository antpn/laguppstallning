from PySide6.QtCore import Signal, QDate, QSignalBlocker
from PySide6.QtWidgets import QWidget, QHBoxLayout, QGroupBox, QVBoxLayout, QLabel, QGridLayout, QComboBox, QPushButton, \
    QFormLayout, QLineEdit, QDateEdit, QMessageBox

from database.connection import Database
from database.crud import omr_kassun, platser_kassun, personal
from entities.person import PersonalWeapons
from gui.views.utils import OrderableList, NewEditRemoveButtonRow, MoveItemsButtons, MoveAddItemsButtons, OrderedItem, \
    NewEditDialog, ja_nej_msg_box, clean_text


class WeaponsDetails(QWidget):
    kassunlista_updated = Signal(int)

    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        self.weapons_info = PersonalWeapons()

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

        # Person
        person_group = QGroupBox("Person")
        person_layout = QVBoxLayout()
        self.person = QComboBox()
        self.vpn_nr = QLineEdit()
        self.rodpunkt_nr = QLineEdit()
        self.vapenlas_nr = QLineEdit()
        self.ksp_grg_nr =  QLineEdit()
        self.vpn_comment =QLineEdit()
        self.vpn_inventerat = QDateEdit()
        self.vpn_inventerat.setCalendarPopup(True)
        self.vpn_inventerat.setDisplayFormat("yyyy-MM-dd")
        self.vpn_inventerat.setMinimumDate(QDate(1800, 1, 1))
        self.vpn_inventerat.setSpecialValueText(" ")

        p_form = QFormLayout()
        p_form.addRow("Person", self.person)
        p_form.addRow("Vapennummer", self.vpn_nr)
        p_form.addRow("Rödpunkt ID", self.rodpunkt_nr)
        p_form.addRow("Vapenlås ID", self.vapenlas_nr)
        p_form.addRow("Grg/ksp nummer", self.ksp_grg_nr)
        p_form.addRow("Kommentar", self.vpn_comment)
        p_form.addRow("Inventerat", self.vpn_inventerat)

        p_button_row = QHBoxLayout()
        p_button_save = QPushButton("Spara")
        p_button_reset = QPushButton("Återställ")
        p_button_row.addWidget(p_button_save)
        p_button_row.addStretch()
        p_button_row.addWidget(p_button_reset)

        person_layout.addStretch()
        person_layout.addLayout(p_form)
        person_layout.addStretch()
        person_layout.addLayout(p_button_row)

        person_group.setLayout(person_layout)

        layout.addWidget(area_group)
        layout.addWidget(positions_group)
        layout.addWidget(person_group)
        self.setLayout(layout)

        # Signals
        move_area_buttons.btn_up.clicked.connect(self.area_widget.move_up)
        move_area_buttons.btn_down.clicked.connect(self.area_widget.move_down)

        area_buttons.new.clicked.connect(self.add_area)
        area_buttons.edit.clicked.connect(self.edit_area)
        area_buttons.drop.clicked.connect(self.drop_area)
        positions_buttons.new.clicked.connect(self.add_position)
        positions_buttons.edit.clicked.connect(self.edit_position)
        positions_buttons.drop.clicked.connect(self.drop_position)

        self.area_widget.order_changed.connect(self.update_area_order)
        self.area_widget.list.selectionModel().selectionChanged.connect(self.area_selection_changed)

        self.positions_widget.list.selectionModel().selectionChanged.connect(self.position_selection_change)

        self.person.currentTextChanged.connect(self.set_weapons_data)

        p_button_save.clicked.connect(self._save_person)
        # p_button_reset.clicked.connect(self._reset_person)

        # Fill data...
        self.update_data()

    def update_data(self):
        self.get_areas()
        self.update_person_dropdown()

    def update_selection(self, position:int|None = None):
        """
        Update the selected area and position.
        :param position: The id for the row in plutonsbefattningar_personal to select the position at.
        :return: None
        """
        if position is None:
            with QSignalBlocker(self):
                self.area_widget.select(None)

        # Get the area id related to the selected position. We need to get it from the DB
        position_data = platser_kassun.select_position(self._db, position)

        with QSignalBlocker(self):
            self.area_widget.select(position_data.omr)
            self.positions_widget.select(position_data.id)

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
        self.get_areas()  # Update the list
        self.area_widget.select(new_id)  # Select the new item

    def edit_area(self):
        """
        Edit an existing area. Update it in the database and list
        :return: None
        """
        # Get the selected item
        edit_area = self.area_widget.get_selected_item()
        if edit_area is None:
            return  # If none is selected we do nothing

        # Launch a dialog prompt to get the new name for the unit
        new_name = NewEditDialog('Område', edit_area.item, self).get_value()

        if new_name is None:
            return  # The dialog was closed or saved with the same value as before

        omr_kassun.update_omrade_name(self._db, edit_area.id, new_name)  # Update the DB
        self.get_areas()  # Update the list
        self.area_widget.select(edit_area.id)  # Select the same unit as before
        self.kassunlista_updated.emit(-1)

    def drop_area(self):
        """
        Remove a subunit from the database
        :return: None
        """
        # Get the selected unit
        edit_area = self.area_widget.get_selected_item()
        if edit_area is None:
            # Do nothing of None is selected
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
        self.get_areas()
        self.area_widget.select(None)
        self.kassunlista_updated.emit(-1)


    def update_area_order(self):
        """
        Update the order of the units in the database
        :return: None
        """
        edit_area = self.area_widget.get_selected_item()
        unit_id = None if edit_area is None else edit_area.id
        changed_areas = [i for i in self.area_widget.get_changed_ordered_items()]
        omr_kassun.update_sort_order(self._db, changed_areas)
        self.get_areas()
        self.area_widget.select(unit_id)
        self.kassunlista_updated.emit(-1)

    def area_selection_changed(self):
        selected_area = self.area_widget.get_selected_item()
        area_id = None if selected_area is None else selected_area.id
        self.set_positions_in_area(area_id)
        self.kassunlista_updated.emit(-1)

    ### MANAGE POSITION FUNCTIONS ###

    def position_selection_change(self):
        """
        The position selection have changed
        :return: None
        """
        selected_position = self.positions_widget.get_selected_item()  # Get the new selected item
        self.update_person_selection(selected_position)  # Update the person selection
        self.kassunlista_updated.emit(selected_position.id)


    def set_positions_in_area(self, area_id: int | None):
        """
        Update the positions list with the positions for the area in fokus.
        :param area_id: The id of the unit to get positions for.
        :return: None
        """
        ordered_items = platser_kassun.select_positions_in_area(self._db, area_id)
        self.positions_widget.set_data(ordered_items)


    ### MANAGE AVAILABLE POSITIONS FUNCTIONS ###

    def add_position(self):
        area_id = self.area_widget.get_selected_item().id
        if area_id is None:
            return

        new_position = NewEditDialog('Placering', None, self).get_value()
        if new_position is None:
            return
        new_id = platser_kassun.insert_position(self._db, new_position, area_id)
        # Update the position list by indicating the area have changed
        # It will get the current selected area item and fetch the positions for that area.
        self.area_selection_changed()
        self.positions_widget.select(new_id)
        self.kassunlista_updated.emit(new_id)

    def edit_position(self):
        edit_position = self.positions_widget.get_selected_item()
        if edit_position is None:
            return

        new_name = NewEditDialog('Placering', edit_position.item, self).get_value()

        if new_name is None:
            return

        platser_kassun.update_position(self._db, edit_position.id, new_name)
        # Update the position list by indicating the area have changed
        # It will get the current selected area item and fetch the positions for that area.
        self.area_selection_changed()
        self.positions_widget.select(edit_position.id)
        self.kassunlista_updated.emit(edit_position.id)

    def drop_position(self):
        """
        Remove an available position from the database. Weapons that have this position will loose it.
        :return: None
        """
        # Get the selected position
        edit_position = self.positions_widget.get_selected_item()
        if edit_position is None:
            # Do nothing of None is selected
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
        # Update the position list by indicating the area have changed
        # It will get the current selected area item and fetch the positions for that area.
        self.area_selection_changed()
        self.positions_widget.select(None)
        self.kassunlista_updated.emit(-1)

    ### MANAGE PERSONS IN POSITION FUNCTIONS ###

    def update_person_selection(self, selected_position: OrderedItem | None):
        """
        Update the combobox person based on the selected position.
        W always update the whole list since it can have been changed in another window.
        :param selected_position: A tuple with the position_id and name, or None if no position is selected.
        :return: None
        """

        if selected_position is None:
            person_id = None
        else:
            person_id = personal.select_person_in_weapons_position(self._db, selected_position.id)

        person_index = self.person.findData(person_id)  # Fint the matching id in the Combobox list
        self.person.setCurrentIndex(person_index)


    def update_person_dropdown(self):
        self.person.clear()  # Empty the list
        self.person.addItem("")  # Add an empty option
        # Fill the list...
        for p in personal.get_personal_list(self._db):
            self.person.addItem(p.name, p.id)

    def set_weapons_data(self):
        """
        Set the weapons data based on what person is selected in the persons combobox
        :return: None
        """
        person_id = self.person.currentData()  # id:t för nya valet
        if person_id is None:
            self.clear_person()
            return

        self.weapons_info = personal.get_weapon_for_person(self._db, person_id)

        self.vpn_nr.setText(self.weapons_info.vpn_nr)
        self.rodpunkt_nr.setText(self.weapons_info.vpn_rodpunkt)
        self.vapenlas_nr.setText(self.weapons_info.vpn_las)
        self.ksp_grg_nr.setText(self.weapons_info.ksp_grg)
        self.vpn_comment.setText(self.weapons_info.vpn_kommentar)
        if self.weapons_info.vpn_inventerat is not None:
            self.vpn_inventerat.setDate(QDate(self.weapons_info.vpn_inventerat))
        else:
            self.vpn_inventerat.clear()

    def clear_person(self):
        self.weapons_info = PersonalWeapons()
        self.vpn_nr.setText("")
        self.rodpunkt_nr.setText("")
        self.vapenlas_nr.setText("")
        self.ksp_grg_nr.setText("")
        self.vpn_comment.setText("")
        self.vpn_inventerat.setDate(self.vpn_inventerat.minimumDate())

    def _save_person(self):
        selected_position = self.positions_widget.get_selected_item()
        if selected_position is None:
            return

        data = PersonalWeapons(
            id=self.person.currentData(),
            vpn_placering=selected_position.id,
            vpn_nr=clean_text(self.vpn_nr.text()),
            vpn_rodpunkt=clean_text(self.rodpunkt_nr.text()),
            vpn_las=clean_text(self.vapenlas_nr.text()),
            ksp_grg=clean_text(self.ksp_grg_nr.text()),
            vpn_kommentar=clean_text(self.vpn_comment.text()),
            vpn_inventerat=None if self.vpn_inventerat.date() == self.vpn_inventerat.minimumDate() else self.vpn_inventerat.date().toPython().isoformat()
        )

        personal.update_weapon_for_person(self._db, data)

        self.kassunlista_updated.emit(selected_position.id)

    # def _reset_person(self):
    #     """
    #     Reset the person to the one stored in the database.
    #     :return:
    #     """
    #     person_index = self.person.findData(self.current_person)  # Fint the matching id in the Combobox list
    #     self.person.setCurrentIndex(person_index)  # Update the selection