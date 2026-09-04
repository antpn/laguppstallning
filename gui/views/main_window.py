from PySide6.QtWidgets import QMainWindow, QListWidget, QStackedWidget, QHBoxLayout, QWidget

from database.connection import Database
from gui.views.personal.main import PersonalWindow
from gui.views.positions.main import PositionsWindow
from gui.views.prio.main import PrioWindow
from gui.views.reports.main import ReportsWindow
from gui.views.weapons.main import WeaponsWindow


class MainWindow(QMainWindow):
    def __init__(self, db:Database):
        super().__init__()
        self.setWindowTitle("Laguppställning")
        self.resize(1000, 800)
        self.db=db

        # Navigation list
        self.nav = QListWidget()
        self.nav.addItem("Personal")
        self.nav.addItem("Befattningar")
        self.nav.addItem("PRIO")
        self.nav.addItem("Kassunlista")
        self.nav.addItem("Rapporter")
        self.nav.setFixedWidth(180)

        # Main windows, already loaded ontop of each other
        self.stack = QStackedWidget()
        self.stack.addWidget(PersonalWindow(db))  # Window 0
        self.stack.addWidget(PositionsWindow(db))  # Window 1
        self.stack.addWidget(PrioWindow(db))  # Window 2
        self.stack.addWidget(WeaponsWindow(db))  # Window 3
        self.stack.addWidget(ReportsWindow(db))  # Window 4

        # Change the window when selection change in the navbar
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)

        # --- Lägg sida vid sida ---
        layout = QHBoxLayout()
        layout.addWidget(self.nav)
        layout.addWidget(self.stack)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Börja på första sidan
        self.nav.setCurrentRow(0)