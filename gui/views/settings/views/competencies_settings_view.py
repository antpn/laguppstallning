from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QGroupBox, QVBoxLayout, QHBoxLayout, QLineEdit, QDialog, QFormLayout, QMessageBox

from database.connection import Database
from database.crud import kompetenser
from entities.kompetenser import Kompetens
from gui.models.competencies import CompetenceModel
from gui.models.signals import DataEvents
from gui.views.utils import BaseTable, NewEditRemoveButtonRow, spara_avbryt_buttons, clean_text, ja_nej_msg_box

@dataclass
class CompetencyEmpty(Kompetens):
    id: int | None = None
    kompetens: str | None = None

class CompetenciesSettingsView(QWidget):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__()

        self._db = db
        self._event_handler = event_handler

        comp_group = QGroupBox("Kompetenser")
        group_layout = QVBoxLayout()
        self.table = GradeTable(db, event_handler)
        buttons = NewEditRemoveButtonRow()
        group_layout.addWidget(self.table)

        group_layout.addLayout(buttons)

        comp_group.setLayout(group_layout)

        layout = QVBoxLayout()
        layout.addWidget(comp_group)

        self.setLayout(layout)

        buttons.new.clicked.connect(self._new_comp)
        buttons.edit.clicked.connect(self._edit_comp)
        buttons.drop.clicked.connect(self._drop_comp)

    def _new_comp(self):
        new_id = EditCompetencyDialog(self._db, self._event_handler, CompetencyEmpty(), self).get_value()
        if new_id is not None:
            self.table.select_object(new_id)

    def _edit_comp(self):
        selection = self._validate_and_get_selected_competency()
        if selection is None:
            return
        edited_id = EditCompetencyDialog(self._db, self._event_handler, selection, self).get_value()
        if edited_id is not None:
            self.table.select_object(edited_id)

    def _drop_comp(self):
        selection = self._validate_and_get_selected_competency()
        if selection is None:
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort kompetens?",
                                      message=f"Är du säker på att du vill ta bort kompetensen?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return
        kompetenser.delete_competency(self._db, selection)
        self._event_handler.kompetenser_changed.emit()

    def _validate_and_get_selected_competency(self) -> Kompetens | None:
            """
            Checks if any row is selected in the table. If not an info box is shown.
            :return: The Entity for the selected object if a row is selected. Else None
            """
            selection = self.table.selected_object()
            if selection is None:
                QMessageBox.information(self, "Ingen kompetens vald",
                                    "Välj en kompetens i listan för att redigera.")
                return None
            else:
                return selection


class GradeTable(BaseTable[Kompetens, CompetenceModel]):

    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(CompetenceModel(db, event_handler))



class EditCompetencyDialog(QDialog):
    def __init__(self, db: Database, event_handler: DataEvents, data: Kompetens | None = None,
                 parent: QWidget | None = None):
        super().__init__(parent=parent)

        self._data = data
        self._db = db
        self._event_handler = event_handler

        self.competency = QLineEdit()
        self.competency.setText(self._data.kompetens or "")

        layout = QVBoxLayout()

        form = QFormLayout()
        form.addRow("Kompetens", self.competency)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self.accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout.addLayout(form)
        layout.addWidget(buttons)

        self.setLayout(layout)

    def accept(self):
        _id = self._saved_button_clicked()
        if _id is None:
            return # Fail. The dialog remains opened
        else:
            self._data.id = _id
            super().accept()

    def get_value(self):
        if self.exec():
            _id = self._saved_button_clicked()
            self._event_handler.kompetenser_changed.emit()
            return self._data.id
        return None  # None = aborted by user

    def _saved_button_clicked(self) -> int | None:

        data = self._get_data_entity()
        if not self._validate_input(data):
            return None

        if data.id is None:
            return kompetenser.insert_competency(self._db, data)
        else:
            kompetenser.update_competency(self._db, data)
            return self._data.id

    def _validate_input(self, data: Kompetens) -> bool:
        if data.kompetens is None or data.kompetens == "":
            QMessageBox.information(self, "Data saknas",
                                    "Kompetens måste ha ett värde innan du kan spara")
            return False
        return True

    def _get_data_entity(self) -> Kompetens:
        entity = Kompetens(
            id = self._data.id,
            kompetens=clean_text(self.competency.text())
        )
        return entity