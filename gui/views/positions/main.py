from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy, QHBoxLayout, QPushButton, QMessageBox

from database.crud import plutonsbefattningar
from gui.views.positions.sections.overview_table import PositionsOverview
from gui.views.positions.sections.positions_details import PositionsDetails
from gui.views.utils import ja_nej_msg_box


class PositionsWindow(QWidget):
    def __init__(self, db):
        super().__init__()

        self._db = db

        # Create an edit and an overview section
        self.section1 = PositionsDetails(db)
        self.section2 = PositionsOverview(db)

        # Lock the size of the details section and make the overview expand
        self.section1.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self.section2.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

        # Add the sections to a layout
        layout = QVBoxLayout()
        layout.addWidget(self.section1)
        layout.addWidget(self.section2)

        self.setLayout(layout)

        # Signals
        self.section2.position_selected.connect(self._table_selection_change)
        self.section1.position_updated.connect(self.section2.model.refresh)

    def _table_selection_change(self):
        """
        Update the data in section one based on the selected row in the table.
        :return: None
        """
        selected_row = self.section2.selected_object()
        self.section1.update_selection(selected_row.enhet_id, selected_row.id)
