from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import QLineEdit

from database.connection import Database
from entities.priobefattningar import Priobefattningar
from gui.models.prio import PriobefattningarModel
from gui.views.utils import BaseTable


class PrioOverview(BaseTable[Priobefattningar, PriobefattningarModel]):
    position_selected = Signal(int)

    def __init__(self, db: Database):
        super().__init__(PriobefattningarModel(db))

        # Filter
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filtrera...")
        self.proxy.setFilterKeyColumn(-1)  # -1 = filtrera över alla kolumner
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self._layout.insertWidget(0, self.search)  # lägg överst, ovanför tabellen

        # Signal change in selection
        self.table.selectionModel().selectionChanged.connect(self._on_selection_changed)

    def _on_selection_changed(self, selected, deselected):
        position = self.selected_object()
        if position is None:
            return
        print(f"{position.befattnings_id} {position.befattning} vald.")
        self.position_selected.emit(position.id)

    def update_table(self, select_id: int) -> None:
        self.model.refresh()
        value = None if select_id == -1 else select_id
        self.select_object(value)