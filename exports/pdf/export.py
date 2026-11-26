from itertools import groupby
from typing import Any

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import SimpleDocTemplate, Paragraph, Flowable, Frame, Table, PageTemplate, Spacer, CondPageBreak

from entities.kassunlista import KassunlistaPersonal
from entities.misc import Pivot
from entities.person import PersonalListPDF, Person, PersonForPdf
from exports.pdf.columns import WEAPONS_COLUMNS, CALL_LIST_COLUMNS, PERSONNEL_COLUMNS, PRIO_COLUMNS, PERSONNEL_WEAPONS, \
    PLATOON_COLUMNS, COMPETENCY_COLUMNS, COMMENT_COLUMNS
from exports.pdf.utils import _group_table_block, _page_decorations, build_table, styles, SIDE_MARGIN, \
    TOP_BOTTOM_MARGIN, HEADER_FONT_SIZE, HEADER_FONT, calc_column_width, truncate, table_style, \
    LEFTPADDING, RIGHTPADDING, cell_paragraph, field, FRAME_PADDING, column_width, HEADER_H, two_columns, row, stack, \
    draw_header


def _template(filepath: str, title: str) -> SimpleDocTemplate:
    return SimpleDocTemplate(
        filepath, pagesize=A4,
        leftMargin=SIDE_MARGIN, rightMargin=SIDE_MARGIN,
        topMargin=TOP_BOTTOM_MARGIN, bottomMargin=TOP_BOTTOM_MARGIN,
        title=title,
    )


def render_call_list_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Larmlista")
    elements: list[Flowable] = [Paragraph("Larmlista", styles()["title"])]
    for enhet, group_iter in groupby(data, key=lambda d: d.enhet):
        elements.append(_group_table_block(enhet, list(group_iter), CALL_LIST_COLUMNS))

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_list_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista")
    elements: list[Flowable] = [
        Paragraph("Personallista", styles()["title"]),
        build_table(data, PERSONNEL_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_weapons_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Personallista - vapen")
    elements: list[Flowable] = [
        Paragraph("Personallista", styles()["title"]),
        build_table(data, PERSONNEL_WEAPONS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_personal_prio_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "PRIO-lista")
    elements: list[Flowable] = [
        Paragraph("PRIO-lista", styles()["title"]),
        build_table(data, PRIO_COLUMNS)
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_positions_report(filepath: str, data: list[PersonalListPDF]) -> None:
    doc = _template(filepath, "Befattningslista")
    elements: list[Flowable] = [Paragraph("Befattningslista", styles()["title"])]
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
    table_data: Any = [cols]
    should_truncate_list = [False, False] + [True] * len(data.columns)
    for i, r in enumerate(rows):
        row = [r, data.row_sum[i]] + data.values[i]
        row_paragraphs = list(map(cell_paragraph, row, widths, should_truncate_list))
        table_data.append(row_paragraphs)

    sum_row = list(map(cell_paragraph, ['SUMMA', data.total_sum] + data.col_sum, widths, should_truncate_list))

    table_data.append(sum_row)

    table = Table(table_data, colWidths=widths, repeatRows=1)
    table.setStyle(table_style())

    doc = _template(filepath, "Sammanställning")

    elements: list[Flowable] = [
        Paragraph("Sammanställning", styles()["title"]),
        table
    ]

    doc.build(elements, onFirstPage=_page_decorations, onLaterPages=_page_decorations)


def render_person_report(filepath: str, data: PersonForPdf) -> None:
    title = f"{data.fornamn} {data.efternamn}"
    subtitle = f"{data.befattning_plut_name or ''} · {data.enhet or ''}"

    doc = _template(filepath, title)
    width = doc.width - 2 * FRAME_PADDING  # The width of the frame
    col_w = column_width(width)

    # Left column: personal info
    left = stack(
        field("FÖDELSEDATUM", data.fodelsedatum),
        field("E-POST", data.epost),
        row(field("TELEFON", data.tel1),
            field("ALTERNATIV TELEFON", data.tel2), width=col_w),
        field("ADRESS", data.adress,
              " ".join(filter(None, [data.postnummer, data.postort]))),
        field("ARBETSPLATS", data.arbete),
    )

    # Right column: service info
    right = stack(
        row(
            field("BEFATTNING PRIO", f"{data.befattning_prio} {data.befattning_prio_name}"),
            field("SEDAN", data.i_befattning_sedan), width=col_w, item_start=[0, col_w/3*2]
        ),
        row(
            field("GRAD", data.grad_name),
            field("SEDAN", data.grad_sedan), width=col_w, item_start=[0, col_w/3*2]
        ),
        row(
            field("VAPENNUMMER", data.vpn_nr),
            field("RÖDPUNKT", data.vpn_rodpunkt),
            field("VAPENLÅS", data.vpn_las), width=col_w, item_start=[0, col_w/3, col_w/3*2]
        )
        ,
        row(
            field("KSP/GRG", data.ksp_grg),
            field("PLACERING", f"{data.vpn_omrade} {data.vpn_placering_number}"), width=col_w, item_start=[0, col_w/3]
        )
    )

    # Left table: Kompetenser
    left_table = [
        Paragraph('Kompetenser', styles()['group']), # Header
        build_table(data.kompetenser, COMPETENCY_COLUMNS) # Table
    ]

    # Right table: Kommentarer
    right_table = [
        Paragraph('Kommentarer', styles()['group']), # Header
        build_table(data.kommentarer, COMMENT_COLUMNS) # Table
    ]

    story: list[Flowable] = [
        Spacer(0, HEADER_H),  # Make room for the header
        two_columns(left, right, width),
        Spacer(0, 9 * mm),
        CondPageBreak(30 * mm),
        two_columns(left_table,
                    right_table,
                    width, splittable=True)
    ]

    def on_first_page(canv, doc):
        draw_header(canv, doc, title, subtitle)
        _page_decorations(canv, doc)

    doc.build(story, onFirstPage=on_first_page, onLaterPages=_page_decorations)
