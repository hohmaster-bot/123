"""The character sheet (package 66, part B; UI/DESIGN_SYSTEM.md section 8): an own READ-ONLY window, opened by the menu
View -> "Character sheet" or F2. One long page (760 to 900 px, in the middle of the window) that scrolls down: the
title, the drives, two sub-columns, the lists of names. The contents are wp/ui/sheet_page.py (the same views as the
game screens); a click on a number opens its Sources, the hover is the hover of the game. It has no command: nothing
on the sheet changes the character. The main window keeps it among its page windows and refreshes it on every topic."""
from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout,
                               QWidget)

from wp.ui.skins.sheet import Sheet
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import sheet_page as sp
from wp.ui import sheet_pdf
from wp.ui.dialog_size import SizedDialog
from wp.ui.resource_row import ClickLabel
from wp.ui.number_click import open_number
from wp.ui.screen_pick import is_new

PAGE = "character_sheet"
MIN_W, MAX_W = 760, 900                # the page of section 8 (UI, not a rule)
FOUR_FROM, FOUR_W, FOUR_H = 1040, 1300, 720     # px: from this width four columns; the first size of the window with them
QWIDGETSIZE_MAX = 16777215             # Qt: no limit
LIST_LEAST = 44                        # px: two lines of a long list are always seen
FRAME_W, WINDOW_H = 40, 780            # room for the scroll bar; the first height of the window
COLUMN_GAP = 24                        # between the two columns of a full-width section
NAME_COLUMNS = 2                       # the lists of names stand in two columns of the full width
STYLE = {"advanced": "muted", "specialized": "warning"}     # the star: silver, the cross-star: gold (theme names)


class SheetRow(QWidget):
    """One line: the label, the mark of a skill, the value; with a number the value is clickable."""

    def __init__(self, row, tip, on_number, close=False):
        super().__init__()
        self.row = row
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel(row.label)
        self.label.setWordWrap(True)
        self.label.setTextFormat(Qt.PlainText)
        lay.addWidget(self.label, 1)
        self.mark = QLabel(sp.STARS.get(row.mark, ""))
        if row.mark:
            self.mark.setObjectName(STYLE[row.mark])
            lay.addWidget(self.mark)
        self.value = ClickLabel(row.value) if row.number else QLabel(row.value)
        self.value.setTextFormat(Qt.PlainText)
        self.value.setWordWrap(not row.number)
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        if row.number:
            self.value.setObjectName("row_label" if close else "value")       # close = the low rows of the four columns
            self.value.setCursor(Qt.PointingHandCursor)
            self.value.clicked.connect(lambda: on_number(row.number))
        if row.value:
            lay.addWidget(self.value, 0 if row.number else 1)
        self.setToolTip(tip)


class CharacterSheet(SizedDialog, QDialog):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.session, self.data, self.rows, self.stale, self.four = win, win.session, None, [], True, False
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setFrameShape(QFrame.NoFrame)
        outer.addWidget(self.scroll)
        self.pdf = cp.by_key(QPushButton(), "sheet_pdf")
        self.pdf.clicked.connect(lambda _=False: sheet_pdf.ask(win))
        low = QHBoxLayout()
        low.addStretch(1)
        low.addWidget(self.pdf)
        outer.addLayout(low)
        self.setMinimumWidth(MIN_W + FRAME_W)
        self.refresh(win.session)
        self.setup_size(win, "page:" + PAGE)

    def sizeHint(self):
        return QSize(FOUR_W, FOUR_H) if is_new(self.win) else QSize(MAX_W + FRAME_W, WINDOW_H)

    def retranslate(self, tr):
        self.data = None                   # the language changed: the page is built again
        self.refresh(self.session)

    def refresh(self, session):
        """Built again only when something on it changed, and only while somebody can see it."""
        self.session = session
        if not (self.isVisible() or self.win.quiet or self.data is None):
            self.stale = True
            return
        self.stale = False
        tr = self.win.tr
        self.pdf.setText(tr("sheet.pdf"))
        cp.grey(self.pdf, session.character is not None, "no_hero")
        page = sp.page(session, tr)
        data = [(sec, [sp.hover(session, tr, row) for row in sec.rows]) for sec in page]
        if data == self.data:
            return
        self.data = data
        name = session.view("sheet")["name"] if page else ""
        self.setWindowTitle(tr("char_sheet.title", name=name) if page else tr("menu." + PAGE))
        self._build(tr)

    def showEvent(self, event):
        super().showEvent(event)
        if self.stale:
            self.refresh(self.session)

    # ------------------------------------------------------------ the page
    def _build(self, tr):
        at = self.scroll.verticalScrollBar().value()
        self.rows = []
        host = QWidget()
        host.setObjectName("central")
        middle = QHBoxLayout(host)
        self.page = QWidget()
        self.page.setMinimumWidth(MIN_W)
        self.page.setMaximumWidth(MAX_W)
        middle.addStretch(1)
        middle.addWidget(self.page, MAX_W)
        middle.addStretch(1)
        box = QVBoxLayout(self.page)
        box.setContentsMargins(0, 0, 0, 0)
        if not self.data:
            empty = QLabel(tr("char_sheet.empty"))
            empty.setWordWrap(True)
            box.addWidget(empty)
        if self.four and self.data:
            self.page.setMaximumWidth(QWIDGETSIZE_MAX)
            return self._four(box, host)
        columns = None
        for sec, tips in self.data:
            frame = self._section(sec, tips)
            if sec.column in (sp.LEFT, sp.RIGHT):
                if columns is None:
                    columns = {}
                    pair = QHBoxLayout()
                    for side in (sp.LEFT, sp.RIGHT):
                        columns[side] = QVBoxLayout()
                        pair.addLayout(columns[side], 1)
                    box.addLayout(pair)
                columns[sec.column].addWidget(frame)
            else:
                box.addWidget(frame)
        for col in (columns or {}).values():
            col.addStretch(1)
        box.addStretch(1)
        self.scroll.setWidget(host)
        self.scroll.verticalScrollBar().setValue(at)

    def _four(self, box, host):
        """Everything on one screen (package 95.8, the drawing ergo_creation_sheet.html): four columns, a long list scrolls inside its block."""
        found, row = {sec.sid: (sec, tips) for sec, tips in self.data}, QHBoxLayout()
        box.addLayout(row, 1)
        for ids in sp.FOUR:
            col = QVBoxLayout()
            row.addLayout(col, 1)
            long = [sid for sid in ids if sid in sp.LONG and sid in found]
            for sid in ids:
                if sid in found:
                    col.addWidget(self._section(*found[sid], one=True, scrolls=sid in long), len(found[sid][0].rows) + 1 if sid in long else 0)
            if not long:
                col.addStretch(1)
        self.scroll.setWidget(host)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        four = is_new(self.win) and self.width() >= FOUR_FROM * asc.number(self.win.session)
        if four != self.four:
            self.four = four
            self._build(self.win.tr)

    def _section(self, sec, tips, one=False, scrolls=False):
        frame = Sheet()
        frame.setObjectName("block")
        lay = QVBoxLayout(frame)
        title = QLabel(sec.title)
        title.setObjectName("block_title")
        lay.addWidget(title)
        grid = QGridLayout()
        grid.setHorizontalSpacing(COLUMN_GAP)
        cols = NAME_COLUMNS if sec.column in (sp.NAMES, sp.FULL) and not one else 1
        if one:
            grid.setVerticalSpacing(0)
            lay.setSpacing(1)
        if scrolls:
            inner, area = QWidget(), QScrollArea()
            inner.setObjectName("list_inner")
            inner.setLayout(grid)
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setAlignment(Qt.AlignTop)
            area.setObjectName("list_area")
            area.setFrameShape(QFrame.NoFrame)
            area.setWidgetResizable(True)
            area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            area.setWidget(inner)
            area.setMinimumHeight(LIST_LEAST)
            area.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Ignored)      # the window gives the height, not the length of the list
            lay.addWidget(area, 1)
        else:
            lay.addLayout(grid)
        for c in range(cols):
            grid.setColumnStretch(c, 1)
        for i, (row, tip) in enumerate(zip(sec.rows, tips)):
            w = SheetRow(row, tip, self.open_number, one)
            self.rows.append((sec.sid, w))
            grid.addWidget(w, i // cols, i % cols)
        return frame

    def open_number(self, number):
        return open_number(self.win, number)


def open_sheet(win):
    """Open (or bring back) the sheet; tests (quiet) get it without showing it."""
    dlg = win.page_windows.get(PAGE)
    if dlg is None:
        dlg = win.page_windows[PAGE] = CharacterSheet(win)
    else:
        dlg.refresh(win.session)
    if not win.quiet:
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()
    return dlg
