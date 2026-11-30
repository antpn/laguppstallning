from openpyxl import Workbook

from entities.kassunlista import KassunlistaPersonal
from entities.misc import Pivot
from entities.person import PersonalListPDF, PersonForPdf, Person
from exports.excel.columns import CALL_LIST_COLUMNS, PERSONNEL_WEAPONS, PRIO_COLUMNS, \
    PLATOON_COLUMNS, WEAPONS_COLUMNS, PERSON_COLUMNS, COMPETENCY_COLUMNS, COMMENT_COLUMNS
from exports.excel.utils import add_sheet
from exports.utils import ColumnSpec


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

def render_personal_list_excel(filepath: str, data: list[Person]) -> None:
    """
    Generate an Excel with all data for the persons within the selected filter, except comments and competency.
    :param filepath: The filepath of the Excel file
    :param data: The data for the data.
    :return: None, it saves an Excel file.
    """
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Personallista', data=data, columns=PERSON_COLUMNS)
    wb.save(filepath)

def render_personal_weapons_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Vapenlista', data=data, columns=PERSONNEL_WEAPONS)
    wb.save(filepath)

def render_personal_prio_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='PRIO-lista', data=data, columns=PRIO_COLUMNS)
    wb.save(filepath)

def render_positions_excel(filepath: str, data: list[PersonalListPDF]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Befattningslista', data=data, columns=PLATOON_COLUMNS)
    wb.save(filepath)

def render_weapons_excel(filepath: str, data: list[KassunlistaPersonal]) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Kassunlista', data=data, columns=WEAPONS_COLUMNS)
    wb.save(filepath)

def render_person_excel(filepath: str, data: PersonForPdf) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook
    add_sheet(workbook=wb, name='Persondata', data=[data], columns=PERSON_COLUMNS)
    add_sheet(workbook=wb, name='Kompetenser', data=data.kompetenser, columns=COMPETENCY_COLUMNS)
    add_sheet(workbook=wb, name='Kommentarer', data=data.kommentarer, columns=COMMENT_COLUMNS)

    wb.save(filepath)

def render_summary_excel(filepath: str, data: Pivot) -> None:
    wb = _get_empty_workbook()  # Create a new Excel workbook

    headers = []
    for h in ['Enhet', 'Antal'] + data.columns:
        headers.append(ColumnSpec(h, h, len(h)*1.7))

    pivot_data = []
    for row, unit in enumerate(data.rows):
        pivot_data.append([unit, data.row_sum[row]] + data.values[row])
    pivot_data.append(['SUMMA', data.total_sum] + data.col_sum)

    add_sheet(workbook=wb, name='Sammanställning', data=pivot_data, columns=headers)

    wb.save(filepath)