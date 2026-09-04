from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QMessageBox
)

from database.crud import kompetenser, personal_kommentar
from entities.kommentar import PersonalKommentar
from entities.kompetenser import PersonalKompetenserView
from gui.models.comments_person import CommentsPersonModel
from gui.models.kompetenser_person import KompetenserPersonModel
from gui.views.modals.comment import CommentDialog
from gui.views.modals.competency import CompetencyDialog
from gui.views.utils import BaseTable, ja_nej_msg_box


class PersonalRelations(QWidget):
    def __init__(self, db):
        super().__init__()
        self._db = db
        self._current_person_id: int | None = None
        self.comp_model = KompetenserPersonModel(self._db)
        self.comment_model = CommentsPersonModel(self._db)

        # --- Vänster: kompetenser ---
        comp_column = QVBoxLayout()
        comp_column.addWidget(QLabel("Kompetenser"))

        self.comp_table = BaseTable(self.comp_model)
        comp_column.addWidget(self.comp_table)

        comp_buttons = QHBoxLayout()
        self.btn_comp_add = QPushButton("Lägg till")
        self.btn_comp_edit = QPushButton("Redigera")
        self.btn_comp_delete = QPushButton("Ta bort")
        comp_buttons.addWidget(self.btn_comp_add)
        comp_buttons.addWidget(self.btn_comp_edit)
        comp_buttons.addWidget(self.btn_comp_delete)
        comp_column.addLayout(comp_buttons)

        # Koppla kompetensknapparna (interna – egna widgets)
        self.btn_comp_add.clicked.connect(self.add_competency)
        self.btn_comp_edit.clicked.connect(self.edit_competency)
        self.btn_comp_delete.clicked.connect(self.delete_competency)

        # --- Höger: kommentarer ---
        comment_column = QVBoxLayout()
        comment_column.addWidget(QLabel("Kommentarer"))

        self.comment_table = BaseTable(self.comment_model)
        comment_column.addWidget(self.comment_table)

        comment_buttons = QHBoxLayout()
        self.btn_comment_add = QPushButton("Lägg till")
        self.btn_comment_edit = QPushButton("Redigera")
        self.btn_comment_delete = QPushButton("Ta bort")
        comment_buttons.addWidget(self.btn_comment_add)
        comment_buttons.addWidget(self.btn_comment_edit)
        comment_buttons.addWidget(self.btn_comment_delete)
        comment_column.addLayout(comment_buttons)

        # Koppla kompetensknapparna (interna – egna widgets)
        self.btn_comment_add.clicked.connect(self.add_comment)
        self.btn_comment_edit.clicked.connect(self.edit_comment)
        self.btn_comment_delete.clicked.connect(self.delete_comment)

        # --- Sätt kolumnerna sida vid sida ---
        layout = QHBoxLayout()
        layout.addLayout(comp_column)
        layout.addLayout(comment_column)
        self.setLayout(layout)

    def selected_comp(self) -> PersonalKompetenserView:
        return self.comp_table.selected_object()

    def selected_comment(self) -> PersonalKommentar:
        return self.comment_table.selected_object()

    def add_competency(self):
        new_comp = PersonalKompetenserView(
            personal_id=self._current_person_id
        )
        dialog = CompetencyDialog(self._db, new_comp)
        if dialog.exec():  # True om användaren tryckte OK
            self.comp_model.refresh(self._current_person_id)  # ladda om listan

    def edit_competency(self):
        selected_comp = self.selected_comp()
        if selected_comp is None:
            return
        dialog = CompetencyDialog(self._db, selected_comp)
        if dialog.exec():
            self.comp_model.refresh(self._current_person_id)

    def delete_competency(self):
        selected_comp = self.selected_comp()  # markerad kompetens (från BaseTable)
        if selected_comp is None:
            return  # inget valt, gör inget

        msg_check_ok = ja_nej_msg_box(parent=self,
                                   title="Ta bort kompetens?",
                                   message=f"Vill du ta bort kompetensen '{selected_comp.kompetens}'?\n"
                                           f"Åtgärden kan inte ångras.",
                                   icon=QMessageBox.Icon.Warning,
                                   default=False)

        if msg_check_ok:
            kompetenser.personal_kompentens_delete(self._db, selected_comp)
            self.comp_model.refresh(self._current_person_id)

    def add_comment(self):
        new_comment = PersonalKommentar(personal_id=self._current_person_id)
        dialog = CommentDialog(self._db, new_comment)
        if dialog.exec():  # True om användaren tryckte OK
            self.comment_model.refresh(self._current_person_id)  # reload comment table

    def edit_comment(self):
        selected_comment = self.selected_comment()
        if selected_comment is None:
            return

        dialog = CommentDialog(self._db, selected_comment)
        if dialog.exec():
            self.comment_model.refresh(self._current_person_id)


    def delete_comment(self):
        selected_comment = self.selected_comment()
        if selected_comment is None:
            return

        msg_check_ok = ja_nej_msg_box(parent=self,
                                      title="Ta bort kommentar?",
                                      message=f"Vill du ta bort kommentaren?\n"
                                              f"Åtgärden kan inte ångras.",
                                      icon=QMessageBox.Icon.Warning,
                                      default=False)

        if msg_check_ok:
            personal_kommentar.delete_comment(self._db, selected_comment)
            self.comment_model.refresh(self._current_person_id)

    def load_person(self, person_id: int):
        self._current_person_id = person_id
        self.comp_model.refresh(person_id)
        self.comment_model.refresh(person_id)
