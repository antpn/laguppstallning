from itertools import groupby
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Flowable, Spacer

from entities.kassunlista import KassunlistaPersonal
from entities.misc import Summary
from entities.person import PersonalListPDF, Person
from exports.pdf.columns import WEAPONS_COLUMNS, CALL_LIST_COLUMNS, PERSONNEL_COLUMNS, PRIO_COLUMNS, PERSONNEL_WEAPONS, \
    PLATOON_COLUMNS, COLLECTION_COLUMNS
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
    elements: list[Flowable] = [Paragraph("Larmlista", _styles()["title"])]
    for enhet, group_iter in groupby(data, key=lambda d: d.enhet):
        elements.append(_group_table_block(enhet, list(group_iter), CALL_LIST_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

def render_personal_list_report(filepath, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista")
    elements: list[Flowable] = [
        Paragraph("Personallista", _styles()["title"]),
        _build_table(data, PERSONNEL_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_weapons_report(filepath, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista - vapen")
    elements: list[Flowable] = [
        Paragraph("Personallista", _styles()["title"]),
        _build_table(data, PERSONNEL_WEAPONS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_prio_report(filepath, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "PRIO-lista")
    elements: list[Flowable] = [
        Paragraph("PRIO-lista", _styles()["title"]),
        _build_table(data, PRIO_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

def render_positions_report(filepath, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Befattningslista")
    elements: list[Flowable] = [Paragraph("Befattningslista", _styles()["title"])]
    for enhet, group_iter in groupby(data, key=lambda d: d.enhet):
        elements.append(_group_table_block(enhet, list(group_iter), PLATOON_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_weapons_report(filepath, data: list[KassunlistaPersonal]) -> None:
    doc = _template(filepath, "Kassunlista")

    elements: list[Flowable] = []

    for omr, group_iter in groupby(data, key=lambda d: d.omrade):
        elements.append(_group_table_block(omr, list(group_iter), WEAPONS_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

def render_summary_report(filepath, data: list[Summary]) -> None:
    doc = _template(filepath, "Sammanställning")
    elements: list[Flowable] = [
        Paragraph("Sammanställning", _styles()["title"]),
        _build_table(data, COLLECTION_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

def render_person_report(filepath, data: Person) -> None:
    doc = _template(filepath, f"{escape(data.fornamn)} {escape(data.efternamn)}")

    elements = [
        Paragraph(f"{escape(data.fornamn)} {escape(data.efternamn)}", _styles()["title"]),
        Paragraph(f"{escape(data.befattning_plut or '')} · {escape(data.enhet or '')}",
                  _styles()["meta"]),
        Spacer(1, 6 * mm),
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)

