from typing import TypeVar, Generic, Any, NamedTuple, Generator

from PySide6.QtGui import QValidator
from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableView, QAbstractItemView, QMessageBox, QDialogButtonBox, \
    QListWidget, QHBoxLayout, QListWidgetItem, QBoxLayout, QPushButton, QDialog, QLineEdit, QFormLayout, QDateEdit, \
    QHeaderView
from PySide6.QtCore import QSortFilterProxyModel, Qt, QItemSelectionModel, Signal, QModelIndex, QSignalBlocker, QDate, \
    QByteArray

from entities.entities import Entity
from gui.models.utils import BaseTableModel

T = TypeVar("T", bound=Entity)
M = TypeVar("M", bound=BaseTableModel)


class OrderedItem(NamedTuple):
    item: Any
    id: int

class NewPositions(NamedTuple):
    id: int
    position: int


class BaseTable(QWidget, Generic[T, M]):
    """Gemensam tabellwidget med proxy, trestegssortering och utseende.
    Subklasser anger sin egen modell."""

    def __init__(self, model: M):
        super().__init__()
        self.model: M = model

        # Proxy round the model. Enables filtering
        self.proxy = QSortFilterProxyModel()
        self.proxy.setSourceModel(self.model)

        # The main table view
        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)

        # Column width
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)
        header.setResizeContentsPrecision(50) # Measure the 200 first rows

        self._columns_fitted = False
        self.model.modelReset.connect(self._fit_columns_once)
        self._fit_columns_once()

        # Sorting
        self.table.setSortingEnabled(False)
        self._sort_column = -1
        self._sort_state = 0
        header.setSortIndicatorShown(False)
        header.sectionClicked.connect(self._on_header_clicked)

        # Grundlayout – bara tabellen; subklasser kan lägga till mer
        self._layout = QVBoxLayout()
        self._layout.addWidget(self.table)
        self.setLayout(self._layout)

        # Filter
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filtrera...")
        self.proxy.setFilterKeyColumn(-1)  # -1 = filtrera över alla kolumner
        self.proxy.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.search.textChanged.connect(self.proxy.setFilterFixedString)
        self._layout.insertWidget(0, self.search)  # lägg överst, ovanför tabellen

    # --- Sortering, identisk för alla tabeller ---
    def _on_header_clicked(self, column: int):
        self.table.horizontalHeader().setSortIndicatorShown(True)
        if column == self._sort_column:
            self._sort_state = (self._sort_state + 1) % 3
        else:
            self._sort_column = column
            self._sort_state = 1
        self._apply_sort()

    def _apply_sort(self):
        header = self.table.horizontalHeader()
        if self._sort_state == 0:
            self.proxy.sort(-1)
            header.setSortIndicator(-1, Qt.SortOrder.AscendingOrder)
            self._sort_column = -1
        elif self._sort_state == 1:
            self.proxy.sort(self._sort_column, Qt.SortOrder.AscendingOrder)
            header.setSortIndicator(self._sort_column, Qt.SortOrder.AscendingOrder)
        else:
            self.proxy.sort(self._sort_column, Qt.SortOrder.DescendingOrder)
            header.setSortIndicator(self._sort_column, Qt.SortOrder.DescendingOrder)

    def _fit_columns_once(self) -> None:
        """Adjust the column width the first time there is data."""
        if self._columns_fitted or self.model.rowCount() == 0:
            return
        self.table.resizeColumnsToContents()
        self._columns_fitted = True

    def save_header_state(self) -> QByteArray:
        return self.table.horizontalHeader().saveState()

    def restore_header_state(self, state: object) -> bool:
        if isinstance(state, QByteArray) and self.table.horizontalHeader().restoreState(state):
            self._columns_fitted = True  # User settings go before auto-fit
            return True
        return False

    # --- Bekvämlighet: hämta objektet på markerad rad ---
    def selected_object(self) -> T | None:
        indexes = self.table.selectionModel().selectedRows()
        if not indexes:
            return None
        source_index = self.proxy.mapToSource(indexes[0])
        return self.model.value_at_row(source_index.row())

    def select_object(self, value: Any, attr: str = 'id') -> None:
        """
        Select the first row in the table that matches the given value in a certain field.
        :param value: The value to find and base the selection on. If value is None the selection is cleared.
        :param attr: The name of the field in the table model to find.
        :return: None
        """

        if value is None:
            self.table.clearSelection()
            return

        row = 0
        for row in range(self.model.rowCount()):
            # Iterate all rows in the data model
            if getattr(self.model.value_at_row(row), attr) == value:
                # Break if the value matches the search for value. The row is found.
                break
        else:
            self.table.clearSelection()
            return # No match

        source_index = self.model.index(row, 0)
        proxy_index = self.proxy.mapFromSource(source_index)  # Translate to the proxy view

        if not proxy_index.isValid():
            # The row is not shown due to some filter
            return

        self.table.selectionModel().select(
            proxy_index,
            QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows
        )
        self.table.setCurrentIndex(proxy_index)
        self.table.scrollTo(proxy_index)  # Scroll th the selected row

class OrderableList(QWidget):
    order_changed = Signal(int)
    def __init__(self, data: list[OrderedItem] | None = None):
        super().__init__()
        self.data: list[OrderedItem] = [] if data is None else data

        self.list = QListWidget()
        self.list.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.list.setAlternatingRowColors(True)
        self.original_order: dict = {} # A dict with {id: index} for the original order.
        self._load_items()

        layout = QHBoxLayout()
        layout.addWidget(self.list)
        self.setLayout(layout)

        self.list.setDragDropMode(QListWidget.DragDropMode.InternalMove)

        self.list.model().rowsMoved.connect(self._rows_moved)

    def _rows_moved(self):
        self.order_changed.emit(1)

    def set_data(self, data: list[OrderedItem] | None) -> None:
        self.data = [] if data is None else data
        self._load_items()

    def _load_items(self):
        with QSignalBlocker(self.list.selectionModel()):
            self.list.clear()
            for index, row in enumerate(self.data): # Iterate over the input data and att the items in that order.
                item = QListWidgetItem(row.item)
                item.setData(Qt.ItemDataRole.UserRole, row.id)  # UserRole is not shown data
                self.list.addItem(item)
                self.original_order[row.id] = index

    def move_up(self):
        row = self.list.currentRow()
        if row <= 0:
            return  # redan överst / inget valt
        item = self.list.takeItem(row)
        self.list.insertItem(row - 1, item)
        self.list.setCurrentRow(row - 1)  # behåll markeringen
        self.order_changed.emit(1)

    def move_down(self):
        row = self.list.currentRow()
        if row < 0 or row >= self.list.count() - 1:
            return  # redan nederst / inget valt
        item = self.list.takeItem(row)
        self.list.insertItem(row + 1, item)
        self.list.setCurrentRow(row + 1)
        self.order_changed.emit(1)

    def select(self, _id: int | None):
        """
        Select an item based on its id. If the id is not found the selection is cleared.
        :param _id: The id for the item, corresponding the id in the OrderedItem tuple.
        None if no item should be selected.
        :return: None
        """

        if _id is None:
            self.list.clearSelection()
            self.list.setCurrentIndex(QModelIndex())
            self.list.viewport().update()
            return

        for row in range(self.list.count()):
            item = self.list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == _id:
                self.list.setCurrentRow(row)
                return

        self.list.clearSelection()

    def get_selected_item(self) -> OrderedItem | None:
        item = self.list.selectedItems()
        if len(item) == 0:
            return None

        #Only one item should be able to be selected
        item = item[0]

        return OrderedItem(
            item=item.data(Qt.ItemDataRole.DisplayRole),
            id=item.data(Qt.ItemDataRole.UserRole)
        )

    def get_changed_ordered_items(self) -> Generator[NewPositions, None, None]:
        for row in range(self.list.count()):
            item = self.list.item(row)
            ordered_item = OrderedItem(
                    item=item.data(Qt.ItemDataRole.DisplayRole),
                    id=item.data(Qt.ItemDataRole.UserRole)
                )
            original_row = self.original_order[ordered_item.id]
            if not row == original_row:
                yield NewPositions(ordered_item.id, row)

    def get_sort_order(self) -> list[OrderedItem]:
        res = []
        for row in range(self.list.count()):
            item = self.list.item(row)
            res.append(
                OrderedItem(
                    item=item.data(Qt.ItemDataRole.DisplayRole),
                    id=item.data(Qt.ItemDataRole.UserRole)
                )
            )
        return res

def ja_nej_msg_box(parent: QWidget, title: str, message: str, icon=QMessageBox.Icon.NoIcon,
                   default: bool = False) -> bool:
    msg_box = QMessageBox(parent)
    msg_box.setWindowTitle(title)
    msg_box.setText(message)
    msg_box.setIcon(icon)
    yes = msg_box.addButton("Ja", QMessageBox.ButtonRole.YesRole)
    no = msg_box.addButton("Nej", QMessageBox.ButtonRole.NoRole)
    if default:
        msg_box.setDefaultButton(yes)
    else:
        msg_box.setDefaultButton(no)

    msg_box.exec()

    return msg_box.clickedButton() == yes


def spara_avbryt_buttons() -> QDialogButtonBox:
    buttons = QDialogButtonBox()
    buttons.addButton("Spara", QDialogButtonBox.ButtonRole.AcceptRole)
    buttons.addButton("Avbryt", QDialogButtonBox.ButtonRole.RejectRole)

    return buttons


def clean_text(text: str) -> str | None:
    """
    Removes leading and trailing whitespace from text and returns None if the string is empty.
    :param text: The text to be cleaned.
    :return: The cleaned text.
    """
    trimmed = text.strip()
    return trimmed if len(trimmed) > 0 else None

def get_date_as_iso(date_dialog: QDateEdit) -> str | None:
    """
    Transform a date from a QDateEdit to a isoformatted string, or None if the date is at its minimum date.
    :param date_dialog: The date from the QDateEdit, extracted by .date()
    :return: An ISO-formatted date string or None if the input date == minimumDate
    """
    the_date:QDate = date_dialog.date()
    if the_date == date_dialog.minimumDate():
        return None
    return the_date.toPython().isoformat()



class NewEditRemoveButtonRow(QBoxLayout):

    def __init__(self):
        super().__init__(QBoxLayout.Direction.LeftToRight)
        self.new = QPushButton("Ny")
        self.edit = QPushButton("Redigera")
        self.drop = QPushButton("Ta bort")
        self.addWidget(self.new)
        self.addWidget(self.edit)
        self.addWidget(self.drop)


class MoveItemsButtons(QBoxLayout):
    def __init__(self):
        super().__init__(QBoxLayout.Direction.TopToBottom)
        self.btn_up = QPushButton("˄")
        self.btn_down = QPushButton("˅")
        self.addStretch()
        self.addWidget(self.btn_up)
        self.addWidget(self.btn_down)
        self.addStretch()


class MoveAddItemsButtons(QBoxLayout):
    def __init__(self):
        super().__init__(QBoxLayout.Direction.TopToBottom)
        self.btn_up = QPushButton("˄")
        self.btn_down = QPushButton("˅")
        self.btn_add = QPushButton("˂")
        self.btn_remove = QPushButton("˃")
        self.addStretch()
        self.addWidget(self.btn_add)
        self.addWidget(self.btn_remove)
        self.addStretch()
        self.addWidget(self.btn_up)
        self.addWidget(self.btn_down)
        self.addStretch()


class NewEditDialog(QDialog):
    def __init__(self, variable: str, default: str | None = None,
                 parent: QWidget | None = None, validator:QValidator | None = None):
        """
        Launch a Modal Dialog box to edit or create a new item
        : variable: Name of the new item
        :param default: The default text to fill the dialog box with.
        """
        super().__init__(parent)
        self.default = default

        self.setWindowTitle(variable)
        # --- Input fields ---
        self.value = QLineEdit()
        self.value.setText(default or "")
        if validator is not None:
            self.value.setValidator(validator)

        form = QFormLayout()
        form.addRow(variable, self.value)

        # --- OK / Exit-buttons ---
        buttons = spara_avbryt_buttons()
        buttons.accepted.connect(self._on_accept)  # Spara-button pushed
        buttons.rejected.connect(self.reject)  # Avbryt-button pushed

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def get_value(self) -> str | None:
        if self.exec():
            cln_txt = clean_text(self.value.text())
            if cln_txt == self.default:
                # No need to do anything since the output is the same as the input
                return None
            else:
                return clean_text(self.value.text())
        return None  # None = användaren avbröt

    def _on_accept(self):
        if clean_text(self.value.text()) is None:
            QMessageBox.warning(self, "Värde saknas", "Fältet kan inte lämnas tomt.")
            return
        else:
            self.accept()
