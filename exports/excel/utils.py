from datetime import date, datetime
from typing import Any, TypeAlias

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from entities.entities import Entity
from exports.utils import ColumnSpec

HEADER_FONT = Font(bold=True)

CELL_VALUES: TypeAlias = float | int | bool | None | str | date | datetime

def add_header(worksheet: Worksheet, index: int, header: str) -> None:
    worksheet.cell(row=1, column=index, value=header)
    worksheet.cell(row=1, column=index).font = HEADER_FONT


def _parse_column_data(data: list[Entity], column: ColumnSpec) -> list[Any]:
    if not isinstance(column.field, list):
        return [getattr(d, column.field) for d in data]
    else:
        return [column.separator.join([str(getattr(d, f) or '') for f in column.field]) for d in data]


def _insert_entity_column(worksheet: Worksheet, index: int, data: list[Entity], column: ColumnSpec) -> None:
    col_data = _parse_column_data(data, column)
    for row, value in enumerate(col_data, start=2):
        worksheet.cell(row=row, column=index, value=value)


def _insert_list_column(worksheet: Worksheet, index: int, data: list[list[CELL_VALUES]]) -> None:
    """
    Add a column to the worksheet
    :param worksheet:
    :param index: The index of the column, starting from 1
    :param data: The data in form of a list of list where the celldata is at data[row][column]
    :return: None, it updates the worksheet.
    """
    col_index = index - 1
    for row, values in enumerate(data, start=2):
        worksheet.cell(row=row, column=index, value=values[col_index])


def _add_column_data_to_worksheet(worksheet: Worksheet, index: int, column: ColumnSpec,
                                  data: list[Entity] | list[list[CELL_VALUES]]) -> None:
    add_header(worksheet, index, column.header)
    if isinstance(data[0], Entity):
        _insert_entity_column(worksheet, index, data, column)
    else:
        # Add data from a list of lists
        _insert_list_column(worksheet, index, data)

    worksheet.column_dimensions[get_column_letter(index)].width = column.width


def add_sheet(workbook: Workbook, name: str, data: list[Entity] | list[list[CELL_VALUES]], columns: list[ColumnSpec]) -> None:
    """
    Add a sheet to a workbook and fill it with data
    :param workbook: The workbook
    :param name: The name of the sheet
    :param data: Data to be added to the sheet. It can be a list of Entity or a list of list with
    data (data[row][column]).
    :param columns: The column names and width for the columns. If data is a list of Entities, the data is selected
    based on the data.field
    :return: None, it updates the workbook.
    """
    ws = workbook.create_sheet(name)
    for index, column in enumerate(columns, start=1):
        _add_column_data_to_worksheet(worksheet=ws, index=index, column=column, data=data)
