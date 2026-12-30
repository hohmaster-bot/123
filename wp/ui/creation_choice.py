"""The parts of the steps "Race" and "Class" (package 102, A4-A7; the drawing ergo/creation.html): the folded row of what is chosen, a description
as plain text with a thin line at its left, the block of one choice: a row for every option with its mark, the whole text beside it."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen
from PySide6.QtWidgets import QCheckBox, QGridLayout, QHBoxLayout, QRadioButton, QVBoxLayout, QWidget

from wp.theme import qss
from wp.ui import components as cp
from wp.ui import creation_widgets as cw
from wp.ui import ns_kit as nk
from wp.ui.creation_bar import themes_color

ROW, SIGN, WHAT, OPTION, TEXT = 38, 20, 176, 330, 760          # px at scale 1 (the drawing)
LINE, AIR = 2, 10                      # px: the thin line of a description, the air behind it
DONE, OPEN = "\u2713", "\u25b2"


class Folded(QWidget):
    """"V  Class   Wizard   d4 ...   [Change]": one line for a finished choice."""

    def __init__(self, scale, done, what, chosen, facts, word, on, focus):
        super().__init__()
        self.setMinimumHeight(round(ROW * scale))
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        sign = cw.label(DONE if done else cp.KINDS["signs"]["warning"], "success" if done else "warning", False)
        sign.setFixedWidth(round(SIGN * scale))
        self.what, self.chosen, self.facts = nk.Elided(what, "word"), nk.Elided(chosen, "title"), nk.Elided(facts, "word")
        self.what.setFixedWidth(round(WHAT * scale))
        self.button = cw.button(word, on, focus=focus, small=False, kind="")
        lay.addWidget(sign)
        lay.addWidget(self.what)
        lay.addWidget(self.chosen, 2)
        lay.addWidget(self.facts, 3)
        lay.addWidget(self.button)


class Described(QWidget):
    """A description is a text, never a frame like a choice (A6)."""

    def __init__(self, page, text):
        super().__init__()
        theme = page.win.main.theme()
        self.ink = themes_color(qss.all_colors(theme, qss.fallback_of(theme))["control_outline"])
        self.label = cw.label(text)
        self.label.setMaximumWidth(round(TEXT * page.scale()))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(AIR, 0, 0, 0)
        lay.addWidget(self.label)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setPen(QPen(self.ink, LINE))
        p.drawLine(LINE // 2, 0, LINE // 2, self.height())
        p.end()


class Option:
    """One option: oid, name, note (grey, the names of its abilities), chosen, fill(layout) = its whole text with its questions, can = may be taken."""

    def __init__(self, oid, name, note, chosen, fill, can=True, why=""):
        self.oid, self.name, self.note, self.chosen, self.fill, self.can, self.why = oid, name, note, chosen, fill, can, why


class Choice(QWidget):
    """The open block of one choice. on_pick(option) = a press on its row; seen = the option whose text stands at the right."""

    def __init__(self, page, options, single, seen, on_pick, narrow, focus="option_"):
        super().__init__()
        self.rows, scale = {}, page.scale()
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setColumnStretch(0 if narrow else 1, 1)
        side = QWidget()
        left = QVBoxLayout(side)
        left.setContentsMargins(0, 0, 0, 0)
        shown = next((o for o in options if o.oid == seen), None) or next((o for o in options if o.chosen), None)
        for o in options:
            box = self.rows[o.oid] = (QRadioButton if single else QCheckBox)(o.name)
            box.setAutoExclusive(False)
            box.setChecked(o.chosen)
            box.setProperty(cw.FOCUS, focus + o.oid)
            box.setToolTip(o.why)
            box.clicked.connect(lambda _=False, b=box, x=o: self.press(b, x, on_pick))
            left.addWidget(box)
            if o.note and not narrow:
                note = cw.label(o.note, "muted")
                note.setContentsMargins(round(SIGN * scale), 0, 0, 0)
                left.addWidget(note)
            if narrow and o is shown:
                left.addWidget(self.text(page, o))
        left.addStretch(1)
        grid.addWidget(side, 0, 0)
        if not narrow:
            side.setFixedWidth(round(OPTION * scale))
            if shown is not None:
                grid.addWidget(self.text(page, shown), 0, 1, Qt.AlignTop)
            else:
                grid.addWidget(cw.label(page.tr("creation.read_option"), "muted"), 0, 1, Qt.AlignTop)

    @staticmethod
    def press(box, option, on_pick):
        """The mark follows what was really taken, never the press alone."""
        box.setChecked(option.chosen)
        QTimer.singleShot(0, box, lambda: on_pick(option))

    @staticmethod
    def text(page, option):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        option.fill(lay)
        lay.addStretch(1)
        return w
