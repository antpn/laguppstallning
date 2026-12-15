from PySide6.QtWidgets import QDialog, QLineEdit, QFormLayout, QDialogButtonBox, QVBoxLayout, QMessageBox


class NewPasswordDialog(QDialog):
    """Ask for password with confirmation."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nytt lösenord")

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)

        form = QFormLayout()
        form.addRow("Lösenord", self.password)
        form.addRow("Upprepa lösenord", self.confirm)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Spara")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Avbryt")
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def _on_accept(self):
        if not self.password.text():
            QMessageBox.warning(self, "Fel", "Lösenordet får inte vara tomt.")
            return
        if self.password.text() != self.confirm.text():
            QMessageBox.warning(self, "Fel", "Lösenorden matchar inte.")
            self.confirm.clear()
            self.confirm.setFocus()
            return
        self.accept()

    @classmethod
    def ask(cls, parent=None) -> str | None:
        dialog = cls(parent)
        if dialog.exec():
            return dialog.password.text()
        return None