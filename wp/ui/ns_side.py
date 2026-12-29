"""The card at the right of a page that has the whole window (package 95.6, the drawing ux_feats.html): the same parts as the small card
(ns_card.py: head, row, note, button, line), but it stays; the text scrolls, the buttons stand at its bottom, the main one last."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk


class SideCard(Sheet):
    def __init__(self):
        super().__init__()
        self.setObjectName("block")
        self.lay = QVBoxLayout(self)
        self.win, self.buttons, self.notes, self.rows, self.name = None, {}, [], [], None

    def show_card(self, win, fill):
        """fill(card) as for ns_card.show; None = an empty card."""
        self.win, self.buttons, self.notes, self.rows, self.name = win, {}, [], [], None
        cp.drop_focus(self)
        nk.clear(self.lay)
        nk.margins(self.lay, lk.INK["scale"])
        gap = nk.px(lk.INK["scale"], "between_y")
        self.lay.setSpacing(gap)
        inner = QWidget()
        inner.setObjectName("list_inner")
        self.text = QVBoxLayout(inner)
        self.text.setContentsMargins(0, 0, 0, 0)
        self.top, self.low = QVBoxLayout(), QVBoxLayout()
        self.low.setSpacing(gap)
        area = QScrollArea()
        area.setObjectName("list_area")
        area.setWidgetResizable(True)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        area.setWidget(inner)
        self.lay.addLayout(self.top)
        self.lay.addWidget(area, 1)
        self.lay.addLayout(self.low)
        if fill is not None:
            fill(self)
        self.text.addStretch(1)

    def head(self, name, total="", tone=""):
        line = QHBoxLayout()
        self.name = nk.label(name, "title")
        self.name.setWordWrap(True)
        value = nk.label(total, "value", Qt.AlignRight)
        nk.paint(value, "tone", tone)
        line.addWidget(self.name, 1)
        line.addWidget(value)
        self.top.addLayout(line)

    def row(self, name, value="", tip="", muted=False):
        line = QHBoxLayout()
        a, b = nk.label(name, "word"), nk.label(str(value), "word" if muted else "line", Qt.AlignRight)
        a.setWordWrap(True)
        b.setToolTip(tip)
        line.addWidget(a, 1)
        line.addWidget(b)
        self.text.addLayout(line)
        self.rows.append((name, str(value)))

    def note(self, text, ns="word"):
        w = nk.label(text, ns)
        w.setWordWrap(True)
        self.text.addWidget(w)
        self.notes.append(text)
        return w

    def rule(self):
        self.text.addWidget(nk.line())

    def _button(self, key, text, do, kind="", tip="", enabled=True, keep=False, checked=None):
        b = self.buttons[key] = nk.Button(text, "b", kind)
        b.setToolTip(tip)
        b.setEnabled(bool(enabled))
        if checked is not None:
            b.dress(lk.LAMP)
            b.setCheckable(True)
            b.setChecked(bool(checked))
        b.clicked.connect(lambda _=False: do())
        return b

    def button(self, key, text, do, **more):
        """The main button stands at the bottom, the others over it."""
        b = self._button(key, text, do, **more)
        self.low.addWidget(b) if more.get("kind") == cp.PRIMARY else self.low.insertWidget(0, b)
        return b

    def line(self, *made):
        lay = QHBoxLayout()
        lay.setSpacing(nk.px(lk.INK["scale"], "between_x"))
        for m in made:
            lay.addWidget(m if isinstance(m, QWidget) else self._button(m[0], m[1], m[2], **(m[3] if len(m) > 3 else {})), 1)
        self.low.insertLayout(0, lay)
