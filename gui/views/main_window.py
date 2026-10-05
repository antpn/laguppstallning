from PySide6.QtWidgets import QMainWindow, QListWidget, QStackedWidget, QHBoxLayout, QWidget, QPushButton, QVBoxLayout, \
    QFileDialog

from database.connection import Database
from exports.export import generate_export
from exports.request import ExportFormat
from gui.views.modals.export import ExportDialog
from gui.views.personal.main import PersonalWindow
from gui.views.positions.main import PositionsWindow
from gui.views.prio.main import PrioWindow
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
        self.nav.setFixedWidth(180)

        # Main windows, already loaded ontop of each other
        self.stack = QStackedWidget()
        self.stack.addWidget(PersonalWindow(db))  # Window 0
        self.stack.addWidget(PositionsWindow(db))  # Window 1
        self.stack.addWidget(PrioWindow(db))  # Window 2
        self.stack.addWidget(WeaponsWindow(db))  # Window 3

        # Bottom button row
        self.bottom_buttons = QHBoxLayout()
        self.export_btn = QPushButton("Exportera")
        self.close_btn = QPushButton("Avsluta")
        self.bottom_buttons.addWidget(self.export_btn)
        self.bottom_buttons.addStretch()
        self.bottom_buttons.addWidget(self.close_btn)

        # Add the buttons below the stack
        stack_and_buttons_layout = QVBoxLayout()
        stack_and_buttons_layout.addWidget(self.stack)
        stack_and_buttons_layout.addLayout(self.bottom_buttons)

        # Change the window when selection change in the navbar
        self.nav.currentRowChanged.connect(self.stack.setCurrentIndex)

        # --- Lägg sida vid sida ---
        layout = QHBoxLayout()
        layout.addWidget(self.nav)
        layout.addLayout(stack_and_buttons_layout)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Börja på första sidan
        self.nav.setCurrentRow(0)

        self.close_btn.clicked.connect(self.close)
        self.export_btn.clicked.connect(self.show_export_dialog)

    def show_export_dialog(self):
        export = ExportDialog.ask(self.db)
        if export is None: return
        print(export)
        path, _ = QFileDialog.getSaveFileName(self, *export.format.save_dialog_args())
        if path is None: return
        generate_export(path, export, self.db)


