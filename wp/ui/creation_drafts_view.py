"""The drafts of the creation window (package 82 D): the question at opening (continue, new, copy, delete) and the
small table of step 1 that puts the kept drafts side by side."""
from PySide6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QListWidget, QVBoxLayout

from wp.app import creation_drafts as dr
from wp.app import creation_rows as rows
from wp.app import creation_view as cv
from wp.app.creation_session import DraftSession, numbers
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui.dialog_size import SizedDialog

COLUMNS = 4                            # drafts in the table of step 1, the present one included (UI)


def row_text(tr, session, draft, when):
    name = draft["name"].strip() or tr("creation.no_name")
    return "%s  -  %s, %s  -  %s" % (name, rows.race_name(tr, session, draft), rows.class_name(tr, session, draft), when)


class StartDialog(SizedDialog, QDialog):
    """Drafts are kept: "Continue" one of them, or "New". self.draft = the chosen one (None = a new one)."""

    def __init__(self, main):
        super().__init__(main)
        self.main, self.draft = main, None
        tr = main.tr
        self.setWindowTitle(tr("creation.title"))
        lay = QVBoxLayout(self)
        lay.addWidget(cw.label(tr("creation.drafts_ask")))
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _=None: self.go_on())
        lay.addWidget(self.list, 1)
        bar = QHBoxLayout()
        self.go_button = cw.button(tr("creation.continue"), self.go_on, kind=cp.PRIMARY, small=False)
        self.copy_button = cw.button(tr("creation.copy"), self.copy, small=False)
        self.delete_button = cw.button(tr("creation.delete"), self.delete, key="delete", small=False)
        self.new_button = cw.button(tr("creation.new"), self.accept, small=False)
        for b in (self.go_button, self.copy_button, self.delete_button):
            bar.addWidget(b)
        bar.addStretch(1)
        bar.addWidget(self.new_button)
        lay.addLayout(bar)
        self.fill()
        self.setup_size(main, "creation_drafts")

    def fill(self, at=0):
        self.found = dr.drafts(self.main.session)
        self.list.clear()
        for _name, draft, when in self.found:
            self.list.addItem(row_text(self.main.tr, self.main.session, draft, when))
        self.list.setCurrentRow(min(at, len(self.found) - 1))

    def chosen(self):
        i = self.list.currentRow()
        return self.found[i] if 0 <= i < len(self.found) else None

    def go_on(self):
        found = self.chosen()
        if found:
            self.draft = found[1]
            self.accept()

    def copy(self):
        found = self.chosen()
        if found:
            dr.copy(self.main.session, found[0], self.main.tr("creation.copy_suffix"))
            self.fill()

    def delete(self):
        found, at = self.chosen(), self.list.currentRow()
        if found and self.main.ask(self.main.tr("creation.delete_ask", name=found[1]["name"] or found[0])):
            dr.delete(self.main.session, found[0])
            self.fill(at)


def compare_block(win):
    """The present draft and the kept ones side by side, or None when there is nothing to compare."""
    others = [(name, d) for name, d, _when in dr.drafts(win.main.session) if name != win.draft.get("file")]
    if not others:
        return None
    tr = win.tr
    columns = [(win.draft["name"].strip() or tr("creation.no_name"), numbers(win.session))]
    for name, draft in others[:COLUMNS - 1]:
        session = DraftSession(win.main.session, draft)
        columns.append((draft["name"].strip() or name, numbers(session)))
    box, lay = cw.frame(tr("creation.compare"))
    grid = QGridLayout()
    for c, (name, _n) in enumerate(columns, 1):
        grid.addWidget(cw.label(name, "block_title"), 0, c)
    for r, key in enumerate(cv.NUMBERS + ("training",), 1):
        grid.addWidget(cw.label(tr("creation.num." + key), "muted", False), r, 0)
        for c, (_name, found) in enumerate(columns, 1):
            grid.addWidget(cw.label(str(found[key]), "", False), r, c)
    grid.setColumnStretch(len(columns) + 1, 1)
    lay.addLayout(grid)
    return box
