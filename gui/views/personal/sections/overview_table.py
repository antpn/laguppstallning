from PySide6.QtCore import Qt, Signal, QItemSelectionModel
from PySide6.QtWidgets import QLineEdit

from entities.person import PersonalShortView
from gui.models.personal import PersonalOverViewModel

from database.connection import Database
from gui.views.utils import BaseTable


class PersonalTabell(BaseTable[PersonalShortView, PersonalOverViewModel]):
    person_selected = Signal(int)

    def __init__(self, db: Database):
        super().__init__(PersonalOverViewModel(db))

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
        person = self.selected_object()
        if person is None:
            return
        print(f"{person.fornamn} {person.efternamn} vald.")
        self.person_selected.emit(person.id)
