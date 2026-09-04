from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class WeaponsWindow(QWidget):
    def __init__(self, db):
        super().__init__()

        self._db = db

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Kommer snart..."))
        self.setLayout(layout)