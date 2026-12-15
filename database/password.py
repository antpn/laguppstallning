"""Change password for the open database.

First the application checks if the password is correct then it asks for the new
password twice."""

from PySide6.QtWidgets import QInputDialog, QLineEdit, QMessageBox

from database.connection import Database, _key_pragma
from gui.views.modals.password_prompt import NewPasswordDialog


def verify_current_password(db: Database, parent=None) -> bool:
    """Ask the user to confirm the current password.
    True = password ok; False = abort."""
    while True:
        password, ok = QInputDialog.getText(
            parent, "Bekräfta identitet", "Nuvarande lösenord:",
            QLineEdit.EchoMode.Password
        )
        if not ok:
            return False
        if password == db.key:
            return True
        QMessageBox.warning(parent, "Fel lösenord", "Försök igen.")


def change_password(db: Database, parent=None) -> bool:
    """Verify old password then change to new password."""
    if not verify_current_password(db, parent):
        return False

    new_key = NewPasswordDialog.ask(parent)
    if new_key is None:
        return False

    conn = db.connect()
    try:
        _key_pragma(conn, "rekey", new_key)
    finally:
        conn.close()

    db.set_key(new_key) # Set the new key
    return True