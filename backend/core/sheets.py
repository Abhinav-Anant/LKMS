"""Excel downloads."""

import io

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def workbook(*sheets) -> bytes:
    """Build a workbook from (title, headings, rows) triples.

    Text is always written as text, so a name starting with "=" is not run as a formula
    and long numbers such as Aadhaar keep every digit.
    """
    book = Workbook()
    book.remove(book.active)
    for title, headings, rows in sheets:
        sheet = book.create_sheet(title[:31])
        for r, row in enumerate([headings, *rows], start=1):
            for c, value in enumerate(row, start=1):
                cell = sheet.cell(row=r, column=c, value=value)
                if isinstance(value, str):
                    cell.data_type = "s"
        for c, heading in enumerate(headings, start=1):
            sheet.cell(row=1, column=c).font = Font(bold=True)
            sheet.column_dimensions[get_column_letter(c)].width = max(12, min(len(str(heading)) + 2, 40))
        sheet.freeze_panes = "A2"
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def download(content: bytes, filename: str) -> HttpResponse:
    response = HttpResponse(content, content_type=XLSX)
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["Cache-Control"] = "private, no-store"
    return response
