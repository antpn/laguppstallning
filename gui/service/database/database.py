from enum import Enum
from pathlib import Path

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import QMessageBox, QFileDialog, QInputDialog, QLineEdit, QWidget

import settings_keys
from database.connection import Database, DatabaseException
from gui.views.modals.password_prompt import NewPasswordDialog
from gui.models.signals import DataEvents

FILE_FILTER = "Databas (*.db)"


class CreateChoice(Enum):
    OPEN_EXISTING = 0
    CREATE_NEW = 1
    CANCEL = 2


def get_db() -> Database | None:
    """
    Run at startup. Check if there is a database path in settings. Else it asks for a path or if a new database s
    should be created.
    When a database is selected from at path or settings it checks the password, validate it and make sure it is
    migrated,
    :return: A Database object.
    """

    # Get the settings path, if it exists.
    settings = QSettings()
    path = str(settings.value(settings_keys.DATABASE_PATH, "", type=str))

    # No path is found, ask the user for a database path or if a new could be created.
    if not path or not Path(path).exists():
        # What should we do?
        create_or_open = _ask_locate_or_create()
        if create_or_open == CreateChoice.OPEN_EXISTING:
            path, _ = QFileDialog.getOpenFileName(None, "Välj databas", "", FILE_FILTER)
        elif create_or_open == CreateChoice.CREATE_NEW:
            db = create_new_database()
            _update_old_database_and_settings(db)
            return db
        else:
            return None

    while (database := _unlock_and_validate(path)) is None:
        create_or_open = _ask_locate_or_create()
        if create_or_open == CreateChoice.OPEN_EXISTING:
            path, _ = QFileDialog.getOpenFileName(None, "Välj databas", "", FILE_FILTER)
        elif create_or_open == CreateChoice.CREATE_NEW:
            db = create_new_database()
            _update_old_database_and_settings(db)
            return db
        else:
            return None

    _update_old_database_and_settings(database)
    return database


def change_database(old_db: Database,
                    envent_handler: DataEvents | None = None,
                    parent_view: QWidget | None = None) -> None:
    """
    Ask for a new database path, validate it, update the old_database and fire change evnet.
    :param old_db: The old database object to update the connection for.
    :param envent_handler: The envent handler to fire when the database have changed.
    :param parent_view: The parent view or None.
    :return: None
    """
    path, _ = QFileDialog.getOpenFileName(
        parent_view, "Välj databas", "", FILE_FILTER
    )
    if not path: return
    db = _unlock_and_validate(path)
    if db is None: return

    _update_old_database_and_settings(db, old_db)
    if envent_handler is not None:
        envent_handler.fire_all()


def create_new_database(
        old_db: Database | None = None,
        envent_handler: DataEvents | None = None,
        parent_view: QWidget | None = None) -> Database | None:
    """Create new DB: Path + password + Migration. None = Cancel."""
    path, _ = QFileDialog.getSaveFileName(parent_view, "Skapa databas", "", FILE_FILTER)
    if not path:
        return None
    key = NewPasswordDialog.ask()
    if key is None:
        return None

    new_db = Database.create_new_database(path, key)
    _update_old_database_and_settings(new_db, old_db)
    if envent_handler is not None:
        envent_handler.fire_all()
    return new_db

def _ask_locate_or_create() -> CreateChoice:
    """Dialog: Choose a corrent DB or create a new. None = cancel."""
    box = QMessageBox()
    box.setWindowTitle("Ingen databas")
    box.setText("Ingen databas hittades inte.\nVad vill du göra?")

    choose_btn = box.addButton("Välj befintlig...", QMessageBox.ButtonRole.AcceptRole)
    create_btn = box.addButton("Skapa ny...", QMessageBox.ButtonRole.ActionRole)
    box.addButton("Avsluta", QMessageBox.ButtonRole.RejectRole)
    box.exec()

    clicked = box.clickedButton()
    if clicked == choose_btn:
        return CreateChoice.OPEN_EXISTING
    if clicked == create_btn:
        return CreateChoice.CREATE_NEW
    return CreateChoice.CANCEL


def _unlock_and_validate(path: str) -> Database | None:
    """Dialog: Promt for password. Then validate it, the database and migrate it"""
    key = _unlock(path)
    if key is None: return None
    try:
        return Database.unlock_and_validate(path, key)
    except DatabaseException as e:
        QMessageBox.critical(None, e.msg_title, e.message)
        return None


def _unlock(path: str) -> str | None:
    """Password loop. Ask for password until correct or aborted
    :param path: The file path to the database.
    :return: The password or None if unlock failed.
    """
    db = Database(path)
    while True:
        password, ok = QInputDialog.getText(
            None, "Lås upp", "Lösenord:", QLineEdit.EchoMode.Password
        )
        if not ok:
            return None
        db.set_key(password)
        if db.key_ok():
            return password
        QMessageBox.warning(None, "Fel lösenord", "Kunde inte låsa upp databasen.")


def _update_old_database_and_settings(new_db: Database, old_db:Database | None = None) -> None:
    """
    Update settings with the new database path
    :param new_db: The new database.
    :param old_db: The old database to update, if there is one. Else None.
    :return: None
    """
    if old_db is not None:
        old_db.set_new_database(new_db)

    settings = QSettings()
    settings.setValue(settings_keys.DATABASE_PATH, str(new_db.db_path))
    settings.sync()
