from PySide6.QtCore import Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QGroupBox, QDialog, QFormLayout, QCheckBox, QMessageBox

from database.connection import Database
from database.crud import priobefattningar, personal
from entities.priobefattningar import Priobefattningar
from gui.models.prio import PriobefattningarModel
from gui.models.signals import DataEvents
from gui.views.utils import BaseTable, NewEditRemoveButtonRow, spara_avbryt_buttons, clean_text, ja_nej_msg_box


class PrioSettingsView(QWidget):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__()

        self._db = db
        self._event_handler = event_handler

        positions_group = QGroupBox("PRIO-befattningar")
        group_layout = QVBoxLayout()
        self.table = PrioTable(db, event_handler)
        buttons = NewEditRemoveButtonRow()
        group_layout.addWidget(self.table)
        group_layout.addLayout(buttons)

        positions_group.setLayout(group_layout)

        layout = QVBoxLayout()
        layout.addWidget(positions_group)

        self.setLayout(layout)

        buttons.new.clicked.connect(self._new_position)
        buttons.edit.clicked.connect(self._edit_position)
        buttons.drop.clicked.connect(self._drop_position)

    def _new_position(self):
        new_id = EditPrioDialog(self._db, self._event_handler, None, self).get_value()
        if new_id is not None:
            self.table.select_object(new_id)
        self._event_handler.priobefattningar_changed.emit()

    def _edit_position(self):
        _id = self._validate_and_get_selected_id()
        if _id is None:
            return

        edited_id = EditPrioDialog(self._db, self._event_handler, _id, self).get_value()
        if edited_id is not None:
            self.table.select_object(edited_id)
        self._event_handler.priobefattningar_changed.emit()

    def _drop_position(self):
        _id = self._validate_and_get_selected_id()
        if _id is None:
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort priobefattning?",
                                      message=f"Är du säker på att du vill ta bort befattningen?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return

        priobefattningar.delete_position(self._db, _id)
        self._event_handler.priobefattningar_changed.emit()

    def _validate_and_get_selected_id(self) -> int | None:
        """
        Checks if any row is selected in the prio table. If not an info box is shown.
        :return: The selected id if a row is selected. Else None
        """
        selection = self.table.selected_object()
        if selection is None:
            QMessageBox.information(self, "Ingen position vald",
                                "Välj en position i listan för att redigera.")
            return None
        else:
            return selection.id


class PrioTable(BaseTable[Priobefattningar, PriobefattningarModel]):

    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(PriobefattningarModel(db, event_handler))

class EditPrioDialog(QDialog):
    def __init__(self, db: Database, event_handler: DataEvents, position_id: int | None = None,
                 parent: QWidget | None = None):
        super().__init__(parent=parent)

        self._position_id = position_id
        self._db = db
        self._event_handler = event_handler

        self.prio_id = QLineEdit()
        self.prio_id.setValidator(QIntValidator())
        self.position_name = QLineEdit()
        self.multiple_in_position = QCheckBox()

        layout = QVBoxLayout()

        prio_form = QFormLayout()
        prio_form.addRow("Befattnings-ID", self.prio_id)
        prio_form.addRow("Befattning", self.position_name)
        prio_form.addRow("Flera i befattning OK", self.multiple_in_position)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self.accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout.addLayout(prio_form)
        layout.addWidget(buttons)

        self.setLayout(layout)
        self._set_data()

    def get_value(self):
        if self.exec():
            _id = self._saved_button_clicked()
            self._event_handler.priobefattningar_changed.emit()
            return _id
        return None  # None = användaren avbröt

    def _set_data(self):
        if self._position_id is None:
            return
        data = priobefattningar.select_priobefattning(self._db, self._position_id)

        self.prio_id.setText(str(data.befattnings_id) or "")
        self.position_name.setText(data.befattning or "")
        if data.flera_ok == 0:
            self.multiple_in_position.setChecked(False)
        else:
            self.multiple_in_position.setChecked(True)

    def _saved_button_clicked(self) -> int | None:
        position_data = self._get_data_entity()

        if position_data.id is None:
            return priobefattningar.insert_position(self._db, position_data)
        else:
            if position_data.flera_ok == 0:
                # Check if there is more than one person in that position, send a warning and clean up if so
                if len(personal.select_persons_in_prio_position(self._db, self._position_id)) > 1:
                    _continue = ja_nej_msg_box(parent=self, title="För måna personer i befattning",
                                               message="Din ändring innebär att det bara får finnas maximalt en person "
                                                       "i denna befattning. Alla personers kopplingar till denna "
                                                       "befattning kommer tas bort om du fortsätter.\n"
                                                       "Vill du fortsätta?",
                                               icon=QMessageBox.Icon.Warning)
                    if not _continue:
                        return

                    personal.clear_prio_position(self._db, self._position_id)

            priobefattningar.update_position(self._db, position_data)

            return self._position_id


    def _get_data_entity(self) -> Priobefattningar:

        entity = Priobefattningar(
            id = self._position_id,
            befattnings_id = int(clean_text(self.prio_id.text())),
            befattning=clean_text(self.position_name.text()),
            flera_ok = int(self.multiple_in_position.isChecked())
        )
        return entity