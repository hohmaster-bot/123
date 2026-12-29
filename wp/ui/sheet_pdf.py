"""The character sheet as a PDF (package 95.8): the same page (sheet_page.py: the numbers of now) on A4 in columns, written by Qt's own PDF
writer, dark letters on white. Nothing is counted here."""
from html import escape

from PySide6.QtCore import QMarginsF, QSizeF
from PySide6.QtGui import QFontInfo, QPageLayout, QPageSize, QPdfWriter, QTextDocument

from wp.ui import sheet_page as sp

MARGIN_MM, POINTS, DPI = 10, 8, 96     # the edge of the page, the size of the letters, the measure of the text
COLUMNS = 3
WIDE = (sp.NAMES, sp.FULL)


def _rows(sec):
    out = []
    for r in sec.rows:
        value = str(getattr(r, "value", "") or "")
        out.append("<tr><td>%s</td><td align='right'><b>%s</b></td></tr>" % (escape(str(r.label)), escape(value)) if value else
                   "<tr><td colspan='2'>%s</td></tr>" % escape(str(r.label)))
    return "".join(out)


def _block(sec):
    return "<p><b>%s</b></p><table width='100%%' cellspacing='0' cellpadding='1'>%s</table>" % (escape(str(sec.title)), _rows(sec))


def html(session, tr):
    """The sections one after another in equal columns: each goes into the column that is the shortest now."""
    page = sp.page(session, tr)
    columns = [["", 0] for _i in range(COLUMNS)]
    for sec in page:
        mine = min(columns, key=lambda c: c[1])
        mine[0] += _block(sec)
        mine[1] += len(sec.rows) + 2
    cells = "".join("<td width='%d%%' valign='top'>%s</td>" % (100 // COLUMNS, text) for text, _n in columns)
    return "<h2>%s</h2><table width='100%%' cellspacing='6'><tr>%s</tr></table>" % (escape(session.view("sheet")["name"] or ""), cells)


def save(session, tr, path, family=""):
    """family = the letters of the window (they know the Russian ones). The number of the pages written, or 0 when the file could not be written."""
    writer = QPdfWriter(path)
    writer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(MARGIN_MM, MARGIN_MM, MARGIN_MM, MARGIN_MM), QPageLayout.Millimeter))
    writer.setTitle(session.view("sheet")["name"] or "")
    doc = QTextDocument()
    font = doc.defaultFont()
    font.setPointSize(POINTS)
    if family:
        font.setFamily(family)
    doc.setDefaultFont(font)
    doc.setDefaultStyleSheet("body, td, p, h2 { color: #000000; } p { margin-top: 6px; margin-bottom: 1px; }")
    doc.documentLayout().setPaintDevice(writer)
    doc.setPageSize(QSizeF(writer.width(), writer.height()))
    doc.setHtml(html(session, tr))
    n = doc.pageCount()
    try:
        doc.print_(writer)
    except (OSError, RuntimeError):
        return 0
    return n


def ask(win):
    """The button of the sheet: where to, then the file."""
    import re
    path = win.ask_path(win.tr("sheet.pdf"), save=True, kinds="PDF (*.pdf)")
    if not path:
        return 0
    path = path if re.search(r"\.pdf$", path, re.I) else path + ".pdf"
    n = save(win.session, win.tr, path, QFontInfo(win.font()).family())
    win.info(win.tr("sheet.pdf"), win.tr("sheet.pdf_done" if n else "sheet.pdf_failed", path=path))
    return n
