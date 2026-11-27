from openpyxl import Workbook

from entities.person import PersonalListPDF
from exports.excel.columns import CALL_LIST_COLUMNS, PERSONNEL_COLUMNS, PERSONNEL_WEAPONS, PRIO_COLUMNS
from exports.excel.utils import add_sheet


def _get_empty_workbook() -> Workbook:
    """
    Generate an empty workbook with no sheets
    :return: A Workbook instance
    """
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def render_call_list_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook = wb, name = 'Larmlista', data = data, columns = CALL_LIST_COLUMNS)
    wb.save(filepath)

def render_personal_list_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Personallista', data=data, columns=PERSONNEL_COLUMNS)
    wb.save(filepath)

def render_personal_weapons_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Vapenlista', data=data, columns=PERSONNEL_WEAPONS)
    wb.save(filepath)

def render_personal_prio_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='PRIO-lista', data=data, columns=PRIO_COLUMNS)
    wb.save(filepath)