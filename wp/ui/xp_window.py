"""The small window "+ experience" (package 87B B-1.3): a number and what it was for, Enter = done; under it what was received,
the newest first, each line can be changed or taken away. No editor mode: experience for an encounter is ordinary play.
Every press = one command (add / edit / remove_experience_entry), one undo, one line of the journal."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QSpinBox, QVBoxLayout,
                               QWidget)

from wp.ui import components as cp
from wp.ui.dialog_size import SizedDialog

RANGE = 9999                           # what can be typed; the rules count only up to their own limit
GAP = 6                                # px


def words(tr, e):
    """One received line: "+100 - encounter"; what the limit did not count is said."""
    what = e.note or tr("xp.level_cost" if e.kind else "xp.no_note")
    text = tr("xp.line", n="%+d" % e.amount, what=what)
    return text if e.entered is None else tr("xp.line_cut", text=text, n=e.entered)


class XpWindow(SizedDialog, QDialog):
    LEAST = (420, 320)

    def __init__(self, win, run=None):
        super().__init__(win)
        self.win, self.run, self.xid = win, run or win.session.dispatch, ""
        tr = win.tr
        self.setAttribute(Qt.WA_DeleteOnClose, not win.quiet)
        self.setWindowTitle(tr("xp.window"))
        lay, top = QVBoxLayout(self), QHBoxLayout()
        self.now = QLabel()
        self.now.setObjectName("value")
        lay.addWidget(self.now)
        self.amount, self.note, self.ok = QSpinBox(), QLineEdit(), cp.kind(QPushButton(), "primary")
        self.amount.setRange(-RANGE, RANGE)
        self.note.setPlaceholderText(tr("xp.note_hint"))
        self.note.returnPressed.connect(self.done_)
        self.amount.lineEdit().returnPressed.connect(self.done_)
        self.ok.setAutoDefault(False)
        self.ok.clicked.connect(lambda _=False: self.done_())
        top.addWidget(self.amount)
        top.addWidget(self.note, 1)
        top.addWidget(self.ok)
        lay.addLayout(top)
        head = QLabel(tr("xp.received"))
        head.setObjectName("muted")
        lay.addWidget(head)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        lay.addWidget(self.scroll, 1)
        self.rows = {}
        self.show_all()
        self.setup_size(win, "xp")
        self.amount.setFocus()
        self.amount.selectAll()

    def show_all(self):
        tr, xp = self.win.tr, self.win.session.view("training")["experience"]
        self.now.setText(tr("xp.now", total=xp["total"], goal=xp["next_level_at"]))
        self.ok.setText(tr("xp.change" if self.xid else "xp.get"))
        page = QWidget()
        col = QVBoxLayout(page)
        col.setSpacing(GAP)
        self.rows = {}
        for e in xp["log"]:
            line, text = QHBoxLayout(), QLabel(words(tr, e))
            text.setWordWrap(True)
            text.setToolTip(e.at)
            edit, drop = cp.by_key(QPushButton(tr("xp.edit")), "edit"), cp.by_key(QPushButton(tr("xp.remove")), "remove")
            for b, do in ((edit, self.pick), (drop, self.drop)):
                b.setAutoDefault(False)
                b.clicked.connect(lambda _=False, one=e, act=do: act(one))
            line.addWidget(text, 1)
            line.addWidget(edit)
            line.addWidget(drop)
            col.addLayout(line)
            self.rows[e.xid] = (text, edit, drop)
        if not self.rows:
            col.addWidget(QLabel(tr("xp.nothing")))
        col.addStretch(1)
        self.scroll.setWidget(page)

    def _did(self, r):
        if not r.ok:
            self.win.refusal(r)
        return r.ok

    def pick(self, e):
        """A received line goes back into the fields; the button changes it."""
        self.xid = e.xid
        self.amount.setValue(int(e.amount if e.entered is None else e.entered))
        self.note.setText(e.note)
        self.show_all()
        self.amount.setFocus()
        self.amount.selectAll()

    def drop(self, e):
        if self._did(self.run("remove_experience_entry", xid=e.xid)):
            self.xid = "" if self.xid == e.xid else self.xid
            self.show_all()

    def done_(self):
        n, note = int(self.amount.value()), self.note.text().strip()
        if self.xid:
            if self._did(self.run("edit_experience_entry", xid=self.xid, amount=n, note=note)):
                self.xid = ""
                self.amount.setValue(0)
                self.note.clear()
                self.show_all()
            return
        if n and self._did(self.run("add_experience", amount=n, note=note)):
            self.accept()


def open_window(win, run=None):
    if win is None or win.session.character is None:
        return None
    win.xp_window = XpWindow(win, run)
    if not win.quiet:
        win.xp_window.open()
    return win.xp_window
