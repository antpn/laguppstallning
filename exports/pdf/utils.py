from copy import copy
from datetime import date, datetime
from functools import cache
from typing import Generator, Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import TableStyle, Paragraph, KeepTogether, Table, Flowable, Spacer, SimpleDocTemplate

from entities.entities import Entity
from exports.pdf.columns import ColumnSpec

HEADER_FONT_SIZE = 9
CELL_FONT_SIZE = 9
SIDE_MARGIN = 10 * mm
TOP_BOTTOM_MARGIN = 20 * mm
HEADER_FONT = "Helvetica-Bold"

#TABLE SETTINGS
HEADER_BG = colors.HexColor("#4a5a6a")
GRID_COLOR = colors.HexColor("#b0b0b0")
ZEBRA = [colors.white, colors.HexColor("#f2f2f2")]

#COLORS
ACCENT = colors.HexColor("#2E5D4B")
MUTED = colors.HexColor("#666666")
RULE = colors.HexColor("#D0D5D2")

#TABLE PADDING
TOPPADDING = 2
BOTTOMPADDING = 2
LEFTPADDING = 2
RIGHTPADDING = 2

# --------------------------------------------------------------------------
# Layout for personal report
# SimpleDocTemplate adds a frame with 6pt padding inside the margins.
# Whatever that is drawn on the canvas must take that into account.
FRAME_PADDING = 6
HEADER_H = 24 * mm      # Area on page one for the header
GUTTER = 10 * mm        # Distance between the columns
FIELD_GAP = 3.5 * mm    # Distance between posts

# Table style without padding, used for layout tables that only holds position
_NO_PADDING = [
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ("TOPPADDING", (0, 0), (-1, -1), 0),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
]
# --------------------------------------------------------------------------


def styles() -> dict[str, ParagraphStyle]:
    """Styles for the document"""
    base = getSampleStyleSheet()
    normal = base["Normal"]
    cell = ParagraphStyle("cell", parent=normal, fontSize=CELL_FONT_SIZE,
                          leading=CELL_FONT_SIZE * 1.2)
    return {
        "title": ParagraphStyle("title", parent=base["Title"], alignment=TA_LEFT),
        "subtitle": ParagraphStyle("subtitle", parent=normal, fontSize=11,
                                   leading=14, textColor=MUTED),
        "group": ParagraphStyle("group", parent=base["Heading2"],
                                textColor=ACCENT, spaceBefore=0),
        "label": ParagraphStyle("label", parent=normal, fontName="Helvetica-Bold",
                                fontSize=7.5, leading=9, textColor=MUTED),
        "value": ParagraphStyle("value", parent=normal, fontSize=10, leading=13),
        "meta": normal,
        "cell": cell,
        "cell_head": ParagraphStyle("cell_head", parent=cell,
                                    fontName="Helvetica-Bold", textColor=colors.white),
    }


def table_style() -> TableStyle:
    """Gemensam stil för alla deltabeller."""
    return TableStyle([
        # Kolumnrubrikraden
        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), HEADER_FONT),
        ("FONTSIZE", (0, 0), (-1, 0), HEADER_FONT_SIZE),
        # Hela tabellen
        ("GRID", (0, 0), (-1, -1), 0.4, GRID_COLOR),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), TOPPADDING),
        ("BOTTOMPADDING", (0, 0), (-1, -1), BOTTOMPADDING),
        ("LEFTPADDING", (0, 0), (-1, -1), LEFTPADDING),
        ("RIGHTPADDING", (0, 0), (-1, -1), RIGHTPADDING),
        # Zebra på dataraderna
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), ZEBRA),
    ])


def field(label: str, *lines: Any) -> list[Flowable]:
    """One information post: one small header with one or more lines under.

    Empty lines are skipped, so field("ADRESS", street, "") is one row.
    """
    st = styles()
    present = [escape(str(v)) for v in lines if v is not None and v != ""]
    value = "<br/>".join(present) or "–"
    return [Paragraph(escape(label), st["label"]), Paragraph(value, st["value"])]


def row(*fields: list[Flowable], width: float, item_start: None | list[float] = None) -> list[Flowable]:
    """Several fields next to each-other in a row."""
    n = len(fields)
    if item_start is not None:
        if not n == len(item_start):
            raise RuntimeError('Number of fields does not match tne number of items in item_start')
        if not item_start[0] == 0:
            raise RuntimeError('The start position of the first field must be 0')
        col_widths = [item_start[i] - item_start[i-1] for i in range(1, len(item_start))] + [width - item_start[-1]]
    else:
        col_widths = [width / n] * n


    t = Table([list(fields)], colWidths=col_widths)
    t.setStyle(TableStyle(_NO_PADDING + [
        ("RIGHTPADDING", (0, 0), (-2, -1), 4 * mm),   # luft mellan posterna
    ]))
    return [t]

def stack(*items: list[Flowable]) -> list[Flowable]:
    """Add multiple instances of rows or fields under each-other"""
    out: list[Flowable] = []
    for item in items:
        out.extend(item)
        out.append(Spacer(0, FIELD_GAP))
    return out[:-1]

def column_width(total_width: float) -> float:
    """The width of one of two columns in two_columns()."""
    return (total_width - GUTTER) / 2

def two_columns(left: list[Flowable], right: list[Flowable],
                total_width: float, splittable: bool = False) -> Table:
    """
    Generate an outer table with one row and two cells, each cell is a column on the page

    :param left: Data for the left column
    :param right: Data for the right column
    :param total_width: The total with of the columns in pt, spacing between columns included, page margins excluded
    :param splittable: If the columns should be spilttable to the next page
    :return: A Table with one row and two cells, each cell is a column on the page.
    """

    col_w = column_width(total_width)
    t = Table([[left, right]], colWidths=[col_w + GUTTER, col_w],
              splitInRow=1 if splittable else 0)
    t.setStyle(TableStyle(_NO_PADDING + [
        ("RIGHTPADDING", (0, 0), (0, 0), GUTTER),
    ]))
    return t

def cell_paragraph(
        content: str | int | float | bool | datetime | date | None,
        cell_size: float,
        should_truncate: bool = True
) -> Paragraph:
    paragraph_style = styles()['cell']
    paragraph_style.alignment = 0

    if content is None:
        text = ""
    elif isinstance(content, bool):
        text = 'Ja' if content else 'Nej'
    elif isinstance(content, datetime):
        text = content.strftime("%Y-%m-%d %H:%M")
    elif isinstance(content, date):
        text = content.strftime("%Y-%m-%d")
    elif isinstance(content, (int, float)):
        text = str(round(content, 2))
        paragraph_style.alignment = 2
    else:
        text = str(content)

    if should_truncate:
        text = truncate(text, cell_size, paragraph_style)

    return Paragraph(escape(text), paragraph_style)


def truncate(text: str, cell_size: float, paragraph_style: ParagraphStyle) -> str:
    """
    Truncate a string so it can fit within a table cell.
    :param text: The text to truncate.
    :param cell_size: The cell size.
    :param paragraph_style: The paragraph style to extract the font style and size from.
    :return: A truncated string, if the string is too long.
    """
    font = paragraph_style.fontName
    font_size = paragraph_style.fontSize

    if stringWidth(text, font, font_size) + LEFTPADDING + RIGHTPADDING <= cell_size:
        return text

    ellipsis_sign = "…"
    ellipsis_w = stringWidth(ellipsis_sign, font, font_size)

    # Klipp tecken för tecken bakifrån tills texten + … ryms
    while text and stringWidth(text, font, font_size) + ellipsis_w +LEFTPADDING + RIGHTPADDING > cell_size:
        text = text[:-1]
    return text + ellipsis_sign


def _page_decorations(canvas, doc):
    """Ritas på varje sida: datum uppe till höger, sidnummer nere till höger."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)

    # Sidhuvud: datum uppe till höger
    canvas.drawRightString(
        doc.pagesize[0] - SIDE_MARGIN,  # höger marginalkant
        doc.pagesize[1] - 12 * mm,  # strax under överkanten
        date.today().isoformat()
    )

    # Sidfot: sidnummer (som förut)
    canvas.drawRightString(
        doc.pagesize[0] - SIDE_MARGIN, 12 * mm, f"Sida {doc.page}"
    )

    canvas.restoreState()

def _get_fields(data:Entity, columns:list[ColumnSpec]) -> Generator[tuple[str, float, bool], None, None]:
    """
    Iterate over the columns in a list of ColumnSpecs and yield the parsed filed, together with column data that can
    go into a _cell_paragraph function.
    :param data: The row data in form of an Entity type.
    :param columns: The columns to parse. If filed is a list the fields will be joined and separated by sep.
    :param sep: The separator to use to separate fields.
    :return: An iterator that yields a tuple of column data (text, col width, truncate)
    """
    for col in columns:
        if not isinstance(col.field, list):
            yield getattr(data, col.field), col.width, col.truncate
        else:
            filed_data = [str(getattr(data, f)) if getattr(data, f) is not None else '' for f in col.field]
            yield col.separator.join(filed_data), col.width, col.truncate

def build_table(rows: list[Entity], columns: list[ColumnSpec]) -> Table:
    data = [[c.header for c in columns]]
    for r in rows:
        data.append([cell_paragraph(txt, wdt, tr) for txt, wdt, tr in _get_fields(r, columns)])

    table = Table(data, colWidths=[c.width for c in columns], repeatRows=1)
    table.setStyle(table_style())

    return table


def _group_table_block(header: str, group_rows: list[Entity], columns: list[ColumnSpec]) -> KeepTogether:
    """Bygg rubrik + deltabell för EN enhet."""
    table = build_table(group_rows, columns)
    header = 'Utan enhet' if header is None else header
    return KeepTogether([
        Paragraph(header, styles()["group"]),
        table,
    ])

def calc_column_width(total_width: float, requested_widths: list[float]) -> list[float]:
    """
    Calculate the allowed column width based on the total width. The longest columns will be shrunk til all columns fit.
    :param total_width: The total allowed width to for all the columns.
    :param requested_widths: The requested widths that the columns wants to have.
    :return: A list of column widths where the longest are shrunk so that all fit.
    """

    def _shrink_cols(sorted_columns: list[tuple[int, float]], n_cols_to_shrink: int
                     ) -> list[tuple[int, float]]:
        # Check if we can shrink the longest columns with less than the second-longest column
        if n_cols_to_shrink >= len(sorted_columns):
            return list(enumerate([total_width/len(sorted_columns)] * len(sorted_columns)))
        n_cols_index = n_cols_to_shrink * -1
        second_longest = sorted_columns[n_cols_index - 1][1]
        rest_of_col_length = sum([l for _, l in sorted_columns[:n_cols_index]])

        if (rest_of_col_length + second_longest * n_cols_to_shrink) <= total_width:
            available_width = total_width - rest_of_col_length
            shrink_col_width = available_width / n_cols_to_shrink
            return [(i, min(w, shrink_col_width)) for i, w in sorted_columns]
        else:
            return _shrink_cols(sorted_columns, n_cols_to_shrink + 1)

    if total_width >= sum(requested_widths):
        return requested_widths

    # Add an index to the columns so we can put them back in the right order again
    id_cols = list(enumerate(requested_widths))

    # Then sort it by length
    id_cols.sort(key=lambda x: x[1])

    shrunk_columns = _shrink_cols(id_cols, 1)
    shrunk_columns.sort()

    return  [width for _, width in shrunk_columns]


def draw_header(canv: Canvas, doc: SimpleDocTemplate, title: str, subtitle: str = "") -> None:
    """
    Draw title and subtitle at the top of the first page.

    The page story must start with Spacer(0, HEADER_H) to make room for the header.

    :param canv: The page canvas
    :param doc: Teh document
    :param title: The title to draw
    :param subtitle: The subtitle to draw
    :return: Nothing it updates the canvas

    """
    st = styles()
    x = doc.leftMargin + FRAME_PADDING
    width = doc.width - 2 * FRAME_PADDING
    top = doc.pagesize[1] - doc.topMargin - FRAME_PADDING

    canv.saveState()
    p = Paragraph(escape(title), st["title"])
    _, h = p.wrapOn(canv, width, HEADER_H)
    y = top - h
    p.drawOn(canv, x, y)

    if subtitle:
        sub = Paragraph(escape(subtitle), st["subtitle"])
        _, h = sub.wrapOn(canv, width, HEADER_H)
        y -= h + 1 * mm
        sub.drawOn(canv, x, y)

    canv.setStrokeColor(ACCENT)
    canv.setLineWidth(1)
    y_rule = top - HEADER_H + 5 * mm
    canv.line(x, y_rule, x + width, y_rule)
    canv.restoreState()

