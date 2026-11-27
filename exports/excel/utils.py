from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from entities.entities import Entity
from exports.utils import ColumnSpec

HEADER_FONT=Font(bold=True)

def _add_header(worksheet:Worksheet, index:int, header:str) -> None:
    worksheet.cell(row=1, column=index, value=header)
    worksheet.cell(row=1, column=index).font = HEADER_FONT

def _parse_column_data(data:list[Entity], column:ColumnSpec) -> list[Any]:
    if not isinstance(column.field, list):
        return [getattr(d, column.field) for d in data]
    else:
        return [column.separator.join([str(getattr(d, f) or '') for f in column.field]) for d in data]


def _add_column_data_to_worksheet(worksheet:Worksheet, index:int, column:ColumnSpec, data:list[Entity]) -> None:
    _add_header(worksheet, index, column.header)
    col_data = _parse_column_data(data, column)
    for row, value in enumerate(col_data, start=2):
        worksheet.cell(row=row, column=index, value=value)

    worksheet.column_dimensions[get_column_letter(index)].width = column.width


def add_sheet(workbook: Workbook, name:str, data:list[Entity], columns: list[ColumnSpec]) -> None:
    ws = workbook.create_sheet(name)
    for index, column in enumerate(columns, start=1):
        _add_column_data_to_worksheet(worksheet=ws, index=index, column=column, data=data)