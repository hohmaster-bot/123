"""The frame of the creation window (package 95.7, the drawing ergo_creation_sheet.html): the button of a step with what is chosen in it, the
column "The hero now" (was -> is) with "Not done yet" under it."""
from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtGui import QFont, QFontMetrics
from PySide6.QtWidgets import QFrame, QGridLayout, QPushButton, QScrollArea, QStyle, QStyleOptionButton, QStylePainter, QVBoxLayout, QWidget

from wp.app import creation_facts as cf
from wp.app import creation_view as cv
from wp.ui import skins
from wp.ui.skins.sheet import Sheet
from wp.ui import creation_widgets as cw

AIR = 8                                # px at the sides of a step button
LINES = 2                              # its words: the step, what is chosen


class StepButton(QPushButton):
    """"2. Race" with its mark at the right edge, under it what is chosen."""

    def __init__(self):
        super().__init__()
        self.setCheckable(True)
        self.setAutoDefault(False)
        self.words, self.chosen, self.mark = "", "", ""

    def put(self, words, chosen, mark):
        self.words, self.chosen, self.mark = words, chosen, mark
        self.setText("%s %s\n%s" % (words, mark, chosen))
        self.setAccessibleName("%s, %s" % (words, chosen))
        self.updateGeometry()

    def bold(self):
        f = QFont(self.font())
        f.setWeight(QFont.DemiBold)
        return f

    def sizeHint(self):
        m = QFontMetrics(self.font())
        return QSize(QFontMetrics(self.bold()).horizontalAdvance(self.words + self.mark) + AIR * LINES + AIR, m.height() * LINES + AIR + AIR // LINES)

    def minimumSizeHint(self):
        return self.sizeHint()

    def paintEvent(self, _event):
        p, o = QStylePainter(self), QStyleOptionButton()
        self.initStyleOption(o)
        o.text = ""
        ink = o.palette.buttonText().color()
        if skins.now() is None:
            p.drawControl(QStyle.CE_PushButton, o)
        else:                              # package 97: a cell of the skin, the chosen step is lit
            skins.now().cell(p, self.rect(), skins.state(self, on=self.isChecked()), False)
            ink = skins.now().q("on_text" if self.isChecked() else "text")
        high = QFontMetrics(self.font()).height()
        top = (self.height() - high * LINES) // LINES
        r = QRect(AIR, top, self.width() - AIR * LINES, high)
        p.setPen(ink)
        p.setFont(self.bold())
        p.drawText(r, Qt.AlignLeft | Qt.AlignVCenter, self.words)
        p.drawText(r, Qt.AlignRight | Qt.AlignVCenter, self.mark)
        p.setFont(self.font())
        p.drawText(r.translated(0, high), Qt.AlignLeft | Qt.AlignVCenter, QFontMetrics(self.font()).elidedText(self.chosen, Qt.ElideRight, r.width()))


class NowColumn(Sheet):
    """The numbers: before this step -> now; the open things: they never hinder."""

    def __init__(self, win):
        super().__init__()
        self.win, self.rows, self.open = win, {}, ()
        self.setObjectName("block")
        self.lay = QVBoxLayout(self)
        self.title = cw.label("", "block_title")
        self.grid = QGridLayout()
        self.grid.setColumnStretch(0, 1)
        self.left = cw.label("", "block_title")
        inner = QWidget()
        self.list = QVBoxLayout(inner)
        self.list.setContentsMargins(0, 0, 0, 0)
        self.area = QScrollArea()
        self.area.setFrameShape(QFrame.NoFrame)
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setWidget(inner)
        self.lay.addWidget(self.title)
        self.lay.addLayout(self.grid)
        self.lay.addWidget(self.left)
        self.lay.addWidget(self.area, 1)

    def show_data(self, before, now):
        tr = self.win.tr
        self.title.setText(tr("creation.now"))
        cw.clear(self.grid)
        self.rows = {}
        for i, (key, was, got, way) in enumerate(cf.changes(before, now)):
            value = cw.label(str(got) if not way else "%s \u2192 %s" % (was, got), "value_good" if way > 0 else "value", False)
            value.setAlignment(Qt.AlignRight)
            self.grid.addWidget(cw.label(tr("creation.num." + key), "", False), i, 0)
            self.grid.addWidget(value, i, 1)
            self.rows[key] = value
        self.open = cv.open_items(tr, self.win.session)
        self.left.setText(tr("creation.not_done"))
        self.left.setVisible(bool(self.open))
        cw.clear(self.list)
        for text in self.open:
            self.list.addWidget(cw.label(text))
        self.list.addStretch(1)
