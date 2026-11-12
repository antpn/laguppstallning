# views/dialogs/export_dialog.py
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QComboBox, QDialogButtonBox, QWidget, QListWidget, QPushButton, QHBoxLayout,
    QListWidgetItem, QGroupBox
)

from database.connection import Database
from database.crud import underenheter, personal
from entities.underenheter import Subunits
from exports.request import ReportType, ExportFormat, ExportRequest


class ExportDialog(QDialog):
    """Samlar användarens exportval och returnerar en ExportRequest.
    Utför ingen export själv – det gör exportmodulen."""

    def __init__(self, db:Database, parent=None):
        super().__init__(parent)
        self._db = db
        self.setWindowTitle("Exportera")

        # Rapportval – fylls genom att loopa enumen, så dialogen
        # aldrig kan glida isär från vad exportmodulen stöder
        self.report = QComboBox()
        for report_type in ReportType:
            self.report.addItem(report_type.label(), report_type)

        # Formatval
        self.format = QComboBox()
        for export_format in ExportFormat:
            self.format.addItem(export_format.label(), export_format)

        filter_units = underenheter.select_all(self._db)

        self.unit_filter = CheckList(filter_units)

        self.unit_group = QGroupBox("Filtrera på underenheter")
        group_layout = QVBoxLayout()
        group_layout.addWidget(self.unit_filter)
        self.unit_group.setLayout(group_layout)

        form = QFormLayout()
        form.addRow("Rapport", self.report)
        form.addRow("Format", self.format)

        # Knappar
        buttons = QDialogButtonBox()
        buttons.addButton("Exportera", QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton("Avbryt", QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        main_layout = QHBoxLayout()
        main_layout.addLayout(form)
        main_layout.addWidget(self.unit_group)

        layout = QVBoxLayout()
        layout.addLayout(main_layout)
        layout.addWidget(buttons)
        self.setLayout(layout)

        self.report.currentIndexChanged.connect(self._update_filter_state)
        self._update_filter_state()

    @classmethod
    def ask(cls, db:Database, parent=None) -> ExportRequest | None:
        """Visa dialogen modalt; returnera beställningen eller None vid avbrott."""
        dialog = cls(db, parent)
        if dialog.exec():
            return dialog._build_request()
        return None

    def _build_request(self) -> ExportRequest:
        """Bygg beställningen av dialogens aktuella val."""
        report_type = self.report.currentData()
        frmt = self.format.currentData()

        if report_type == ReportType.PERSON:
            fltr=SelectPerson(self._db).get_value()
        else:
            fltr=self.unit_filter.filtered_ids()

        return ExportRequest(
            report=report_type,
            format=frmt,
            filter_by=fltr
        )

    def _update_filter_state(self):
        report: ReportType = self.report.currentData()
        self.unit_filter.setEnabled(report.filter_by_unit())

class CheckList(QWidget):
    """Flervalslista med kryssbara rader och Alla/Ingen-knappar.
    Generell: tar (text, id)-par, returnerar ibockade id:n."""

    def __init__(self, items: list[Subunits]):
        super().__init__()

        self.list = QListWidget()

        self.btn_all = QPushButton("Alla")
        self.btn_none = QPushButton("Ingen")
        self.btn_all.clicked.connect(lambda: self._set_all(Qt.CheckState.Checked))
        self.btn_none.clicked.connect(lambda: self._set_all(Qt.CheckState.Unchecked))

        buttons = QHBoxLayout()
        buttons.addWidget(self.btn_all)
        buttons.addWidget(self.btn_none)
        buttons.addStretch()

        layout = QVBoxLayout()
        layout.addWidget(self.list)
        layout.addLayout(buttons)
        self.setLayout(layout)

        self.set_items(items)

    def set_items(self, items: list[Subunits]) -> None:
        """Fyll listan med (visningstext, id)-par."""
        self.list.clear()

        if len(items) > 0:
            for item in items:
                item_widget = QListWidgetItem(item.enhet)
                item_widget.setFlags(item_widget.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item_widget.setCheckState(Qt.CheckState.Checked)
                item_widget.setData(Qt.ItemDataRole.UserRole, item.id)
                self.list.addItem(item_widget)

        # Sätt alltid en "Utan enhet"
        item_widget = QListWidgetItem("Utan enhet")
        item_widget.setFlags(item_widget.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item_widget.setCheckState(Qt.CheckState.Unchecked)
        item_widget.setData(Qt.ItemDataRole.UserRole, None)
        self.list.addItem(item_widget)

    def filtered_ids(self) -> list[int]:
        """
        Get a list of all subunits ids in the list that area selected or
        all items if none is selected.
        If the list is disabled an empty list is returned.
        :return: A list of all subunits ids.
        """
        if not self.isEnabled():
            return []
        selected = self.checked_ids()
        if len(selected) == 0:
            return self.all_ids()
        else:
            return selected


    def checked_ids(self) -> list[int]:
        """Returnera id:n för ibockade rader."""
        return [
            self.list.item(row).data(Qt.ItemDataRole.UserRole)
            for row in range(self.list.count())
            if self.list.item(row).checkState() == Qt.CheckState.Checked
        ]

    def all_ids(self) -> list[int]:
        """
        Get a list of all subunits ids in the list.
        :return: The id from the database for all subunits.
        """
        return [
            self.list.item(row).data(Qt.ItemDataRole.UserRole)
            for row in range(self.list.count())
        ]

    def _set_all(self, state: Qt.CheckState) -> None:
        for row in range(self.list.count()):
            self.list.item(row).setCheckState(state)

class SelectPerson(QDialog):
    def __init__(self, db: Database, parent: QWidget | None = None):
        """
        Launch a Modal Dialog box to select a person
        """
        super().__init__(parent)

        self.setWindowTitle("Välj person")
        # --- Input fields ---
        self.person = QComboBox()
        form = QFormLayout()
        form.addRow("Person", self.person)

        # --- OK / Exit-buttons ---
        buttons = QDialogButtonBox()
        buttons.addButton("Ok", QDialogButtonBox.ButtonRole.AcceptRole)
        buttons.addButton("Avbryt", QDialogButtonBox.ButtonRole.RejectRole)
        buttons.accepted.connect(self.accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

        for p in personal.get_personal_list(db):
            self.person.addItem(p.name, p.id)

    def get_value(self) -> int | None:
        if self.exec():
            return self.person.currentData()
        return None  # None = användaren avbröt
