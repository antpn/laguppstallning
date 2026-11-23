from itertools import groupby
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import SimpleDocTemplate, Paragraph, Flowable, Spacer, Table

from entities.kassunlista import KassunlistaPersonal
from entities.misc import Pivot
from entities.person import PersonalListPDF, Person
from exports.pdf.columns import WEAPONS_COLUMNS, CALL_LIST_COLUMNS, PERSONNEL_COLUMNS, PRIO_COLUMNS, PERSONNEL_WEAPONS, \
    PLATOON_COLUMNS
from exports.pdf.utils import _group_table_block, _page_decorations, _build_table, _styles, SIDE_MARGIN, \
    TOP_BOTTOM_MARGIN, HEADER_FONT_SIZE, HEADER_FONT, calc_column_width, truncate, CELL_FONT_SIZE, table_style, \
    LEFTPADDING, RIGHTPADDING, _cell_paragraph


def _template(filepath: str, title: str) -> SimpleDocTemplate:
    return SimpleDocTemplate(
        filepath, pagesize=A4,
        leftMargin=SIDE_MARGIN, rightMargin=SIDE_MARGIN,
        topMargin=TOP_BOTTOM_MARGIN, bottomMargin=TOP_BOTTOM_MARGIN,
        title=title,
    )


def render_call_list_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Larmlista")
    elements: list[Flowable] = [Paragraph("Larmlista", _styles()["title"])]
    for enhet, group_iter in groupby(data, key=lambda d: d.enhet):
        elements.append(_group_table_block(enhet, list(group_iter), CALL_LIST_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_list_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista")
    elements: list[Flowable] = [
        Paragraph("Personallista", _styles()["title"]),
        _build_table(data, PERSONNEL_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_weapons_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista - vapen")
    elements: list[Flowable] = [
        Paragraph("Personallista", _styles()["title"]),
        _build_table(data, PERSONNEL_WEAPONS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_prio_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "PRIO-lista")
    elements: list[Flowable] = [
        Paragraph("PRIO-lista", _styles()["title"]),
        _build_table(data, PRIO_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_positions_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Befattningslista")
    elements: list[Flowable] = [Paragraph("Befattningslista", _styles()["title"])]
    for enhet, group_iter in groupby(data, key=lambda d: d.enhet):
        elements.append(_group_table_block(enhet, list(group_iter), PLATOON_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_weapons_report(filepath: str, data: list[KassunlistaPersonal]) -> None:
    doc = _template(filepath, "Kassunlista")

    elements: list[Flowable] = []

    for omr, group_iter in groupby(data, key=lambda d: d.omrade):
        elements.append(_group_table_block(omr, list(group_iter), WEAPONS_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_summary_report(filepath: str, data: Pivot) -> None:
    header_paragraph = ParagraphStyle(name='header', parent=getSampleStyleSheet()["Normal"],
                                      fontName=HEADER_FONT, fontSize=HEADER_FONT_SIZE)
    cell_paragraph = ParagraphStyle("cell", parent=getSampleStyleSheet()["Normal"],
                                    fontSize=CELL_FONT_SIZE, leading=CELL_FONT_SIZE,
                                    )
    cols = data.columns
    # Calculate the width in points for all columns, without truncation
    request_widths = [stringWidth(c, HEADER_FONT, HEADER_FONT_SIZE) + LEFTPADDING + RIGHTPADDING for c in cols]
    # Shorten the longest columns so all will fit. Except the 'Enhet' and 'Antal'. They are fixed at 15 mm and 10 mm
    widths = calc_column_width(165 * mm, request_widths)

    # Truncate the columns if needed
    cols = [truncate(c, w, header_paragraph) for c, w in zip(cols, widths)]
    widths = [15 * mm, 10 * mm] + widths
    cols = ['Enhet', 'Antal'] + cols
    rows = data.rows
    table_data:Any = [cols]
    should_truncate_list = [False, False] + [True] * len(data.columns)
    for i, r in enumerate(rows):
        row = [r, data.row_sum[i]] + data.values[i]
        row_paragraphs = list(map(_cell_paragraph, row, widths, should_truncate_list))
        table_data.append(row_paragraphs)

    sum_row = list(map(_cell_paragraph, ['SUMMA', data.total_sum] + data.col_sum, widths, should_truncate_list))

    table_data.append(sum_row)

    table = Table(table_data, colWidths=widths, repeatRows=1)
    table.setStyle(table_style())


    doc = _template(filepath, "Sammanställning")
    elements: list[Flowable] = [
        Paragraph("Sammanställning", _styles()["title"]),
        table
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_person_report(filepath: str, data: Person) -> None:
    doc = _template(filepath, f"{escape(data.fornamn)} {escape(data.efternamn)}")

    elements = [
        Paragraph(f"{escape(data.fornamn)} {escape(data.efternamn)}", _styles()["title"]),
        Paragraph(f"{escape(data.befattning_plut_name or '')} · {escape(data.enhet or '')}",
                  _styles()["meta"]),
        Spacer(1, 6 * mm),
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)
