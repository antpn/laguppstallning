import os
from typing import NamedTuple, Callable

from PySide6.QtWidgets import QMessageBox

from database.connection import Database
from database.crud import personal, platser_kassun, plutonsbefattningar_personal
from database.crud.personal import get_personnel_for_pdf
from database.crud.plutonsbefattningar_personal import get_personnel_positions_for_pdf
from entities.entities import Entity
from entities.person import Person
from exports.excel.export import render_call_list_excel, render_personal_list_excel, render_personal_weapons_excel, \
    render_personal_prio_excel, render_positions_excel, render_weapons_excel, render_summary_excel, render_person_excel
from exports.pdf.export import render_weapons_report, render_call_list_report, render_personal_list_report, \
    render_personal_prio_report, render_personal_weapons_report, render_positions_report, render_summary_report, \
    render_person_report
from exports.request import ExportRequest, ReportType, ExportFormat



class ExportFunctions(NamedTuple):
    function: Callable[[str, list[Entity]], None] | Callable[[str, Person], None]
    query: Callable[[Database], list[Entity]] | Callable[[Database, list[int]], list[Entity]] | Callable[[Database, int], Entity]
    filter_function: bool
    kwargs: dict = {}

EXPORT_PDF_FUNCTIONS = {
    ReportType.CALL_LIST: ExportFunctions(
        function=render_call_list_report,
        query=get_personnel_for_pdf,
        filter_function=True,
        kwargs={"order_by": "e.sorteringsordning NULLS LAST, pb.sorteringsordning NULLS LAST",
            "extra_filter":"p.id IS NOT NULL"}
    ),
    ReportType.PERSONNEL: ExportFunctions(
        function=render_personal_list_report,
        query=get_personnel_for_pdf,
        filter_function=True,
        kwargs={"order_by": "namn NULLS LAST",
            "extra_filter":"p.id IS NOT NULL"}
    ),
    ReportType.PERSONNEL_WEAPONS: ExportFunctions(
        function=render_personal_weapons_report,
        query=get_personnel_for_pdf,
        filter_function=True,
        kwargs={
            "order_by": "namn NULLS LAST",
            "extra_filter":"p.id IS NOT NULL"
        }
    ),
    ReportType.POSITION_PRIO:  ExportFunctions(
        function=render_personal_prio_report,
        query=get_personnel_for_pdf,
        filter_function=True,
        kwargs={
            "order_by": "befattnings_id NULLS LAST, namn NULLS LAST",
            "extra_filter": "befattnings_id IS NOT NULL"
        }
    ),
    ReportType.POSITION_PLATOON: ExportFunctions(
        function=render_positions_report,
        query=get_personnel_positions_for_pdf,
        filter_function=True,
        kwargs={
            "order_by": "e.sorteringsordning NULLS LAST, pb.sorteringsordning NULLS LAST",
        }
    ),
    ReportType.WEAPONS: ExportFunctions(
        function=render_weapons_report,
        query=platser_kassun.select_kassunlista_view,
        filter_function=False
    ),
    ReportType.PERSON: ExportFunctions(
        function=render_person_report,
        query=personal.get_person_for_pdf,
        filter_function=True
    ),
    ReportType.SUMMARY: ExportFunctions(
        function=render_summary_report,
        query=plutonsbefattningar_personal.get_summary,
        filter_function=False
    ),
}

EXPORT_EXCEL_FUNCTIONS = {
    ReportType.CALL_LIST:  ExportFunctions(
        function=render_call_list_excel,
        query=get_personnel_for_pdf,
        filter_function=True,
        kwargs={
            "order_by": "e.sorteringsordning NULLS LAST, pb.sorteringsordning NULLS LAST",
            "extra_filter":"ppb.id IS NOT NULL"}
    ),
    ReportType.PERSONNEL: ExportFunctions(
        function=render_personal_list_excel,
        query=personal.select_persons,
        filter_function=True,
        kwargs={"order_by": "efternamn NULLS LAST"}
    ),
    ReportType.PERSONNEL_WEAPONS: ExportFunctions(
        function=render_personal_weapons_excel,
        query=get_personnel_for_pdf,
        filter_function=False,
        kwargs={
            "order_by": "namn NULLS LAST",
            "extra_filter":"ppb.id IS NOT NULL"
        }
    ),
    ReportType.POSITION_PRIO: ExportFunctions(
        function=render_personal_prio_excel,
        query=get_personnel_for_pdf,
        filter_function=False,
        kwargs={
            "order_by": "befattnings_id NULLS LAST, namn NULLS LAST",
            "extra_filter": "befattnings_id IS NOT NULL"
        }
    ),
    ReportType.POSITION_PLATOON: ExportFunctions(
        function=render_positions_excel,
        query=get_personnel_positions_for_pdf,
        filter_function=False,
        kwargs={
            "order_by": "e.sorteringsordning NULLS LAST, pb.sorteringsordning NULLS LAST",
            "extra_filter": "b.befattning IS NOT NULL"
        }
    ),
    ReportType.WEAPONS: ExportFunctions(
        function=render_weapons_excel,
        query=platser_kassun.select_kassunlista_view,
        filter_function=False
    ),
    ReportType.PERSON: ExportFunctions(
        function=render_person_excel,
        query=personal.get_person_for_pdf,
        filter_function=True
    ),
    ReportType.SUMMARY: ExportFunctions(
        function=render_summary_excel,
        query=plutonsbefattningar_personal.get_summary,
        filter_function=False
    ),
}


def generate_export(path: str, request: ExportRequest, db:Database):
    export_functions = None
    if request.format == ExportFormat.PDF:
        export_functions = EXPORT_PDF_FUNCTIONS[request.report]
    elif request.format == ExportFormat.XLSX:
        export_functions = EXPORT_EXCEL_FUNCTIONS[request.report]

    if export_functions is None:
        QMessageBox.critical(None, "Export misslyckades",
                             "Denna export är ännu inte implementerad.")
        return
    else:
        func, q_func, to_filter, kwargs = export_functions

    q_args = [db]
    if to_filter:
        q_args += [request.filter_by]

    try:
        data = q_func(*q_args, **kwargs)
        func(path, data)
    except Exception as e:
        QMessageBox.critical(None, "Export misslyckades",
                             "Exporten stötte på ett oväntat fel och kunde inte genomföras")
        raise e

    # Lyckades – erbjud att öppna
    box = QMessageBox()
    box.setIcon(QMessageBox.Icon.Information)
    box.setWindowTitle("Export klar")
    box.setText(f"Rapporten har sparats till:\n{path}")

    open_btn = box.addButton("Öppna", QMessageBox.ButtonRole.AcceptRole)
    box.addButton("Stäng", QMessageBox.ButtonRole.RejectRole)
    box.exec()

    if box.clickedButton() == open_btn:
        os.startfile(path)
