from PySide6.QtWidgets import QDialog, QLineEdit, QFormLayout, QVBoxLayout, QMessageBox, QWidget

from database.connection import Database
from database.crud import personal_kommentar
from entities.kommentar import PersonalKommentar
from gui.models.signals import DataEvents
from gui.views.utils import spara_avbryt_buttons


class CommentDialog(QDialog):
    def __init__(self, db: Database, comment: PersonalKommentar, event_hander:DataEvents, parent:QWidget|None = None):
        super().__init__(parent=parent)
        self._db = db
        self._event = event_hander
        self._comment = comment
        # If comment is None this is an insert new, else it's update
        self._create = True if comment.id is None else False

        self.setWindowTitle("Kommentar")

        # --- Input fields ---
        self.comment = QLineEdit()
        form = QFormLayout()
        form.addRow("Kommentar", self.comment)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self._on_accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

        if not self._create:
            self._load_existing()

    def _load_existing(self):
        self.comment.setText(self._comment.kommentar or "")

    def _on_accept(self):

        if not self.comment.text().strip():
            # Empty field in comment in not accepted
            QMessageBox.warning(self, "Tom kommentar", "Kommentarsfältet kan inte vara tomt.")
            return

        comment = PersonalKommentar(
            id=self._comment.id,
            personal_id=self._comment.personal_id,
            kommentar=self.comment.text())

        if self._create:
            personal_kommentar.insert_comment(self._db, comment)
        else:
            personal_kommentar.update_comment(self._db, comment)
        self._event.personal_kommentar_changed.emit()
        self.accept()