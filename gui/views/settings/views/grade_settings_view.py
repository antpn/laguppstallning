from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QGroupBox, QVBoxLayout, QLineEdit, QDialog, QFormLayout, QMessageBox, QHBoxLayout

from database.connection import Database
from database.crud import grader
from entities.grader import GradesTable
from gui.models.grades import GradeModel
from gui.models.signals import DataEvents
from gui.views.utils import NewEditRemoveButtonRow, BaseTable, spara_avbryt_buttons, clean_text, ja_nej_msg_box, \
    MoveItemsButtons


class GradeSettingsView(QWidget):
    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__()

        self._db = db
        self._event_handler = event_handler

        positions_group = QGroupBox("Grader")
        group_layout = QVBoxLayout()
        group_hor_layout = QHBoxLayout()
        self.table = GradeTable(db, event_handler)
        buttons = NewEditRemoveButtonRow()
        move_grade_buttons = MoveItemsButtons()
        group_hor_layout.addWidget(self.table)
        group_hor_layout.addLayout(move_grade_buttons)

        group_layout.addLayout(group_hor_layout)
        group_layout.addLayout(buttons)

        positions_group.setLayout(group_layout)

        layout = QVBoxLayout()
        layout.addWidget(positions_group)

        self.setLayout(layout)

        buttons.new.clicked.connect(self._new_grade)
        buttons.edit.clicked.connect(self._edit_grade)
        buttons.drop.clicked.connect(self._drop_grade)
        move_grade_buttons.btn_up.clicked.connect(self._move_grade_up)
        move_grade_buttons.btn_down.clicked.connect(self._move_grade_down)

    def _new_grade(self):
        new_id = EditGradeDialog(self._db, self._event_handler, None, self).get_value()
        if new_id is not None:
            self.table.select_object(new_id)

    def _edit_grade(self):
        _id = self._validate_and_get_selected_id()
        if _id is None:
            return

        edited_id = EditGradeDialog(self._db, self._event_handler, _id, self).get_value()
        if edited_id is not None:
            self.table.select_object(edited_id)

    def _drop_grade(self):

        _id = self._validate_and_get_selected_id()
        if _id is None:
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort grad?",
                                      message=f"Är du säker på att du vill ta bort graden?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)
        if not msg_check_ok:
            return
        grader.delete_grade(self._db, _id)
        self._event_handler.grader_changed.emit()

    def _move_grade_up(self):
        _id = self._validate_and_get_selected_id()
        if _id is None:
            return
        grader.move_grade_up(self._db, _id)
        self._event_handler.grader_changed.emit()
        self.table.select_object(_id)

    def _move_grade_down(self):
        _id = self._validate_and_get_selected_id()
        if _id is None:
            return
        grader.move_grade_down(self._db, _id)
        self._event_handler.grader_changed.emit()
        self.table.select_object(_id)

    def _validate_and_get_selected_id(self) -> int | None:
            """
            Checks if any row is selected in the prio table. If not an info box is shown.
            :return: The selected id if a row is selected. Else None
            """
            selection = self.table.selected_object()
            if selection is None:
                QMessageBox.information(self, "Ingen grad vald",
                                    "Välj en grad i listan för att redigera.")
                return None
            else:
                return selection.id


class GradeTable(BaseTable[GradesTable, GradeModel]):

    def __init__(self, db: Database, event_handler: DataEvents):
        super().__init__(GradeModel(db, event_handler))

        # Filter
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filtrera...")
        self.proxy.setFilterKeyColumn(-1)  # -1 = filtrera över alla kolumner
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self._layout.insertWidget(0, self.search)  # lägg överst, ovanför tabellen


class EditGradeDialog(QDialog):
    def __init__(self, db: Database, event_handler: DataEvents, grade_id: int | None = None,
                 parent: QWidget | None = None):
        super().__init__(parent=parent)

        self._grade_id = grade_id
        self._db = db
        self._event_handler = event_handler
        self.sort_order = None

        self.short_grade = QLineEdit()
        self.grade_name = QLineEdit()

        layout = QVBoxLayout()

        prio_form = QFormLayout()
        prio_form.addRow("Förkortning", self.short_grade)
        prio_form.addRow("Grad", self.grade_name)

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
            self._event_handler.grader_changed.emit()
            return _id
        return None  # None = användaren avbröt

    def _set_data(self):
        pass
        if self._grade_id is None:
            return
        data = grader.select_grade(self._db, self._grade_id)

        self.short_grade.setText(str(data.forkortning) or "")
        self.grade_name.setText(data.grad or "")
        self.sort_order = data.sorteringsordning

    def _saved_button_clicked(self) -> int:

        data = self._get_data_entity()

        if data.id is None:
            return grader.insert_grade(self._db, data)
        else:
            grader.update_grade(self._db, data)
            return self._grade_id


    def _get_data_entity(self) -> GradesTable:
        entity = GradesTable(
            id = self._grade_id,
            forkortning = clean_text(self.short_grade.text()),
            grad=clean_text(self.grade_name.text()),
            sorteringsordning = self.sort_order
        )
        return entity