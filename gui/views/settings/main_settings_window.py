from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QListWidget, QStackedWidget, QHBoxLayout, QPushButton, QVBoxLayout, QWidget, \
    QTreeWidget, QTreeWidgetItem

from database.connection import Database
from gui.models.signals import DataEvents
from gui.views.settings.views.competencies_settings_view import CompetenciesSettingsView
from gui.views.settings.views.database_settings_view import DatabaseSettingsView
from gui.views.settings.views.grade_settings_view import GradeSettingsView
from gui.views.settings.views.platoon_settings_view import PlatoonSettingsView
from gui.views.settings.views.platoon_type_settings_view import PlatoonTypeSettingsView
from gui.views.settings.views.prio_settings_view import PrioSettingsView
from gui.views.settings.views.weapons_settings_view import WeaponsSettingsView


class SettingsDialog(QDialog):
    """
    Main dialog containing a detail edit view and a view containing two tables. One for competency and one for comments.
    """
    def __init__(self, db:Database, event_handler:DataEvents, parent:QWidget | None =None):
        super().__init__(parent=parent)

        self._db = db
        self._event_handler = event_handler

        # Navigation list
        self.nav = QTreeWidget()
        self.nav.setHeaderHidden(True)
        database_menu_item = QTreeWidgetItem(self.nav, ["Databas"])
        positions_menu_item = QTreeWidgetItem(self.nav, ["Befattningar"]) # Not selectable parent
        platoon_positions_menu_item = QTreeWidgetItem(positions_menu_item, ["Plutonsbefattningar"])
        position_type_menu_item = QTreeWidgetItem(positions_menu_item, ["Befattningstyper"])
        prio_positions_menu_item = QTreeWidgetItem(positions_menu_item, ["PRIO"])
        grades_menu_item = QTreeWidgetItem(self.nav, ["Grader"])
        competency_menu_item = QTreeWidgetItem(self.nav, ["Kompetenser"])
        weapon_positions_menu_item = QTreeWidgetItem(self.nav, ["Vapenpositioner"])
        database_menu_item.setData(0, Qt.ItemDataRole.UserRole, 0)
        platoon_positions_menu_item.setData(0, Qt.ItemDataRole.UserRole, 1)
        position_type_menu_item.setData(0, Qt.ItemDataRole.UserRole, 2)
        prio_positions_menu_item.setData(0, Qt.ItemDataRole.UserRole, 3)
        grades_menu_item.setData(0, Qt.ItemDataRole.UserRole, 4)
        competency_menu_item.setData(0, Qt.ItemDataRole.UserRole, 5)
        weapon_positions_menu_item.setData(0, Qt.ItemDataRole.UserRole, 6)


        self.nav.setFixedWidth(180)

        # Main windows, already loaded ontop of each other
        self.stack = QStackedWidget()
        self.stack.addWidget(DatabaseSettingsView(self._db, self._event_handler))  # Window 0
        self.stack.addWidget(PlatoonSettingsView(self._db, self._event_handler))  # Window 1
        self.stack.addWidget(PlatoonTypeSettingsView(self._db, self._event_handler))  # Window 2
        self.stack.addWidget(PrioSettingsView(self._db, self._event_handler))  # Window 3
        self.stack.addWidget(GradeSettingsView(self._db, self._event_handler)) # Window 4
        self.stack.addWidget(CompetenciesSettingsView(self._db, self._event_handler))  # Window 5
        self.stack.addWidget(WeaponsSettingsView(self._db, self._event_handler))  # Window 6

        self.nav.currentItemChanged.connect(self._on_nav_changed)

        # Bottom button row
        self.bottom_buttons = QHBoxLayout()
        self.close_btn = QPushButton("Avbryt")
        self.bottom_buttons.addStretch()
        self.bottom_buttons.addWidget(self.close_btn)

        # Add the buttons below the stack
        stack_and_buttons_layout = QVBoxLayout()
        stack_and_buttons_layout.addWidget(self.stack)
        stack_and_buttons_layout.addLayout(self.bottom_buttons)

        # --- Lägg sida vid sida ---
        layout = QHBoxLayout()
        layout.addWidget(self.nav)
        layout.addLayout(stack_and_buttons_layout)


        self.close_btn.clicked.connect(self.close)

        self.setLayout(layout)

    def _on_nav_changed(self, current, previous):
        if current is None:
            return
        page = current.data(0, Qt.ItemDataRole.UserRole)
        if page is not None:
            self.stack.setCurrentIndex(page)