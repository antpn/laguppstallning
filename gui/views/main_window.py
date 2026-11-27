from typing import Callable, NamedTuple

from PySide6.QtCore import Qt, QSettings, QByteArray
from PySide6.QtGui import QAction, QHideEvent
from PySide6.QtWidgets import QMainWindow, QStackedWidget, QHBoxLayout, QWidget, QPushButton, QVBoxLayout, \
    QFileDialog, QMenu, QDialog

import settings_keys
from database.connection import Database
from gui.models.positions import PersonalBefattningarViewModel
from gui.models.prio import PriobefattningarPersonalModel
from gui.models.signals import DataEvents
from gui.models.utils import BaseTableModel
from gui.models.weapons import WeaponsModel
from gui.views.settings.main_settings_window import SettingsDialog
from gui.views.modals.export import ExportDialog
from gui.views.personal.main import PersonalWindow
from exports.export import generate_export
from gui.views.utils import BaseTable

ModelFactory = Callable[[], BaseTableModel]


class ViewSpec(NamedTuple):
    id: str
    title: str
    model_factory: Callable[[], BaseTableModel]


class MainWindow(QMainWindow):
    def __init__(self, db: Database, events: DataEvents):
        super().__init__()
        self.setWindowTitle("Laguppställning")
        self.resize(1000, 800)
        self.db = db
        self._events = events

        # Main windows, already loaded ontop of each other
        self.stack = QStackedWidget()
        self.stack.addWidget(PersonalWindow(db, events))  # Window 0

        # Bottom button row
        self.bottom_buttons = QHBoxLayout()
        self.view_btn = QPushButton("Vyer")
        view_menu = QMenu(self.view_btn)
        for spec in view_dialog_table_models(self.db, self._events):
            action = QAction(spec.title, view_menu)
            action.triggered.connect(lambda *_, s=spec: self._show_view_dialog(s))
            view_menu.addAction(action)
        self.view_btn.setMenu(view_menu)
        self.export_btn = QPushButton("Exportera")
        self.settings_btn = QPushButton("Inställningar")
        self.close_btn = QPushButton("Avsluta")
        self.bottom_buttons.addWidget(self.view_btn)
        self.bottom_buttons.addWidget(self.export_btn)
        self.bottom_buttons.addWidget(self.settings_btn)
        self.bottom_buttons.addStretch()
        self.bottom_buttons.addWidget(self.close_btn)

        # Add the buttons below the stack
        layout = QVBoxLayout()
        layout.addWidget(PersonalWindow(db, events))
        layout.addLayout(self.bottom_buttons)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.close_btn.clicked.connect(self.close)
        self.export_btn.clicked.connect(self._show_export_dialog)
        self.settings_btn.clicked.connect(self._show_settings_dialog)

    def _show_view_dialog(self, spec: ViewSpec) -> None:
        window = ViewWindow(spec, self)
        window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        window.show()

    def _show_export_dialog(self):
        export = ExportDialog.ask(self.db)
        if export is None: return
        print(export)
        path, _ = QFileDialog.getSaveFileName(self, *export.format.save_dialog_args())
        if path is None or path == '': return
        generate_export(path, export, self.db)

    def _show_settings_dialog(self):
        SettingsDialog(self.db, self._events, parent=self).exec()


def view_dialog_table_models(db: Database, event_handler: DataEvents) -> list[ViewSpec]:
    dialog_table_models = [
        ViewSpec('befattningar', 'Befattningar', lambda: PersonalBefattningarViewModel(db, event_handler)),
        ViewSpec('prio', 'PRIO-Lista', lambda: PriobefattningarPersonalModel(db, event_handler)),
        ViewSpec('weapons', 'Kassunlista', lambda: WeaponsModel(db, event_handler))
    ]
    return dialog_table_models


class ViewWindow(QDialog):
    def __init__(self, spec: ViewSpec, parent: QWidget | None = None):
        super().__init__(parent)
        self.setWindowTitle(spec.title)
        self._geometry_key = settings_keys.view_window_geometry(spec.id)
        self._header_key = settings_keys.view_window_header(spec.id)

        model = spec.model_factory()
        model.setParent(self)  # modellen förstörs tillsammans med fönstret

        self._table = BaseTable(model)

        layout = QVBoxLayout(self)
        layout.addWidget(self._table)

        self._restore_geometry()
        self._table.restore_header_state(QSettings().value(self._header_key))

    def _restore_geometry(self) -> None:
        geometry = QSettings().value(self._geometry_key)
        if isinstance(geometry, QByteArray) and self.restoreGeometry(geometry):
            return
        self.resize(800, 500)

    def hideEvent(self, event: QHideEvent) -> None:
        settings = QSettings()
        settings.setValue(self._geometry_key, self.saveGeometry())
        settings.setValue(self._header_key, self._table.save_header_state())
        super().hideEvent(event)
