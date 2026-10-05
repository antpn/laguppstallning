from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy, QHBoxLayout, QPushButton, QFileDialog

from gui.views.weapons.sections.overview_table import WeaponsOverview
from gui.views.weapons.sections.weapons_details import WeaponsDetails


class WeaponsWindow(QWidget):
    def __init__(self, db):
        super().__init__()

        self._db = db

        self.section1 = WeaponsDetails(db)
        self.section2 = WeaponsOverview(db)
        button_row = QHBoxLayout()
        button_row.addStretch()

        self.section2.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout()
        layout.addWidget(self.section1)
        layout.addWidget(self.section2)
        layout.addLayout(button_row)

        self.setLayout(layout)

        self.section1.kassunlista_updated.connect(self.section2.update_table)
        self.section2.position_selected.connect(self.section1.update_selection)
