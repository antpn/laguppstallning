from datetime import date, datetime
from typing import Generator
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import TableStyle, Paragraph, KeepTogether, Table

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

TOPPADDING = 2
BOTTOMPADDING = 2
LEFTPADDING = 2
RIGHTPADDING = 2


def _styles():
    """Textstilar för dokumentet."""
    base = getSampleStyleSheet()
    return {
        "title": base["Title"],
        "group": ParagraphStyle('heading', parent=base["Heading2"],
                                leading=base["Heading2"].fontSize),  # grupprubriker
        "meta": base["Normal"],
        "cell": ParagraphStyle(
            "cell", parent=base["Normal"],
            fontSize=CELL_FONT_SIZE, leading=CELL_FONT_SIZE,
        ),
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


def _cell_paragraph(
        content: str | int | float | bool | datetime | date | None,
        cell_size: float,
        should_truncate: bool = True
) -> Paragraph:
    paragraph_style = _styles()['cell']

    if content is None:
        text = ""
    elif isinstance(content, bool):
        text = 'Ja' if content else 'Nej'
    elif isinstance(content, (date, datetime)):
        text = content.isoformat()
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

def _build_table(rows: list[Entity], columns: list[ColumnSpec]) -> Table:
    data = [[c.header for c in columns]]
    for r in rows:
        data.append([_cell_paragraph(txt, wdt, tr) for txt, wdt, tr in _get_fields(r, columns)])

    table = Table(data, colWidths=[c.width for c in columns], repeatRows=1)
    table.setStyle(table_style())

    return table


def _group_table_block(header: str, group_rows: list[Entity], columns: list[ColumnSpec]) -> KeepTogether:
    """Bygg rubrik + deltabell för EN enhet."""
    table = _build_table(group_rows, columns)
    header = 'Utan enhet' if header is None else header
    return KeepTogether([
        Paragraph(header, _styles()["group"]),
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




