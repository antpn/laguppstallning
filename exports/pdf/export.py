from itertools import groupby

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph

from entities.kassunlista import KassunlistaView
from entities.person import PersonalListPDF
from exports.pdf.columns import WEAPONS_COLUMNS, CALL_LIST_COLUMNS, PERSONNEL_COLUMNS
from exports.pdf.utils import _group_table_block, _page_decorations, _build_table, _styles, SIDE_MARGIN, \
    TOP_BOTTOM_MARGIN


def _template(filepath: str, tilte:str)->SimpleDocTemplate:
    return SimpleDocTemplate(
        filepath, pagesize=A4,
        leftMargin=SIDE_MARGIN, rightMargin=SIDE_MARGIN,
        topMargin=  TOP_BOTTOM_MARGIN, bottomMargin=TOP_BOTTOM_MARGIN,
        title=tilte,
    )

def render_call_list_report(filepath, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Larmlista")
    elements = [Paragraph("Larmlista", _styles()["title"])]
    for enhet, group_iter in groupby(data, key=lambda d: d.enhet):
        elements.append(_group_table_block(enhet, list(group_iter), CALL_LIST_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

def render_personal_list_report(filepath, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista")
    elements = [Paragraph("Personallista", _styles()["title"])]
    elements.append(_build_table(data, PERSONNEL_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

def render_weapons_report(filepath, data: list[KassunlistaView]) -> None:
    doc = _template(filepath, "Kassunlista")

    elements = []

    for omr, group_iter in groupby(data, key=lambda d: d.omrade):
        elements.append(_group_table_block(omr, list(group_iter), WEAPONS_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)
