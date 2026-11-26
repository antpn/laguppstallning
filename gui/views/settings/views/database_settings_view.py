from gui.models.signals import DataEvents

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QFileDialog, QMessageBox
)

from database.connection import Database
from database.password import change_password
from gui.service.database.database import create_new_database, change_database

from settings_keys import DATABASE_PATH


class DatabaseSettingsView(QWidget):
    """Databassektionen i inställningsfönstret: sökväg (pending tills
    apply), skapa ny databas och lösenordsbyte (direkta handlingar)."""

    def __init__(self, db: Database, event_handler:DataEvents):
        super().__init__()
        self._db = db
        self._event_handler = event_handler

        # Pending-värdet: det som yttre Spara ska verkställa
        db_path = str(QSettings().value(DATABASE_PATH, "", type=str))

        # --- Rad 1: sökvägen + ändra ---
        self.path_field = QLineEdit(db_path)
        self.path_field.setReadOnly(True)              # visning, inte inmatning

        self.btn_change = QPushButton("Ändra...")
        self.btn_change.clicked.connect(self._change_path)

        path_row = QHBoxLayout()
        path_row.addWidget(QLabel("Databas"))
        path_row.addWidget(self.path_field)
        path_row.addWidget(self.btn_change)

        # --- Rad 2: handlingarna ---
        self.btn_create = QPushButton("Skapa ny databas...")
        self.btn_create.clicked.connect(self._create_database)

        self.btn_password = QPushButton("Byt lösenord...")
        self.btn_password.clicked.connect(self._change_password)

        action_row = QHBoxLayout()
        action_row.addWidget(self.btn_create)
        action_row.addWidget(self.btn_password)
        action_row.addStretch()

        layout = QVBoxLayout()
        layout.addLayout(path_row)
        layout.addLayout(action_row)
        self.setLayout(layout)

    def _change_path(self):
        change_database(self._db, self._event_handler, self)
        self.path_field.setText(self._db.db_path)

    def _create_database(self):
        create_new_database(self._db, self._event_handler, self)
        self.path_field.setText(self._db.db_path)

    def _change_password(self):
        if change_password(self._db, self):
            QMessageBox.information(
                self, "Lösenord bytt",
                "Lösenordet för den öppna databasen har ändrats."
            )

