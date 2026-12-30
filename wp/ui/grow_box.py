"""The value of an effect with "It grows" beside it (package 99, stage 4 point 6): a line of text as before; the button opens a small
window: "from level N so much" or "+1 for every N", and writes the formula. An unknown formula stays the text it is."""
from PySide6.QtWidgets import QDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QSpinBox, QVBoxLayout, QWidget

from wp.app import grow_words as gw
from wp.ui import ok_box
from wp.ui import popups
from wp.ui.dialog_size import SizedDialog
from wp.ui.ns_button import Word

MANY, LEVELS, ROWS = 999, 20, 5        # the ranges of the boxes and the lines of the table (UI, not a rule)


def _spin(value, low, high):
    box = QSpinBox()
    box.setRange(low, high)
    box.setValue(int(value))
    return box


class GrowDialog(SizedDialog, QDialog):
    def __init__(self, win, text, done):
        super().__init__(win)
        tr, self.done_ = win.tr, done
        self.setWindowTitle(tr("grow.title"))
        found = gw.read(text) or (gw.STEPS, ())
        lay = QVBoxLayout(self)
        self.kind = popups.Combo()
        for k in (gw.STEPS, gw.EACH):
            self.kind.addItem(tr("grow.kind." + k), k)
        lay.addWidget(self.kind)
        self.steps, self.each = QWidget(), QWidget()
        form = QFormLayout(self.steps)
        self.rows = []
        have = list(found[1]) if found[0] == gw.STEPS else []
        for i in range(max(ROWS, len(have) + 1)):
            level, value = _spin(have[i][0] if i < len(have) else 0, 0, LEVELS), _spin(have[i][1] if i < len(have) else 0, -MANY, MANY)
            level.setSpecialValueText("-")
            row = QHBoxLayout()
            for w in (QLabel(tr("grow.level")), level, QLabel(tr("grow.so_much")), value):
                row.addWidget(w)
            form.addRow(row)
            self.rows.append((level, value))
        form = QFormLayout(self.each)
        _k, base, variable, n = found if found[0] == gw.EACH else (gw.EACH, 0, "bab", 1)
        self.base, self.n, self.variable = _spin(base, -MANY, MANY), _spin(n, 1, MANY), popups.Combo()
        for v in gw.VARIABLES:
            self.variable.addItem(tr("grow.var." + v), v)
        self.variable.setCurrentIndex(self.variable.findData(variable))
        for key, w in (("base", self.base), ("n", self.n), ("what", self.variable)):
            form.addRow(tr("grow." + key), w)
        for w in (self.steps, self.each):
            lay.addWidget(w)
        box = ok_box.buttons(tr, "save")
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        lay.addWidget(box)
        self.kind.setCurrentIndex(self.kind.findData(found[0]))
        self.kind.currentIndexChanged.connect(lambda _=0: self.sync())
        self.sync()
        self.setup_size(win, "grow")

    def sync(self):
        steps = self.kind.currentData() == gw.STEPS
        self.steps.setVisible(steps)
        self.each.setVisible(not steps)

    def text(self):
        if self.kind.currentData() == gw.EACH:
            return gw.each(self.base.value(), self.variable.currentData(), self.n.value())
        return gw.steps([(a.value(), v.value()) for a, v in self.rows if a.value() > 0])

    def accept(self):
        self.done_(self.text())
        super().accept()


class GrowBox(QWidget):
    """It speaks like a QLineEdit."""

    def __init__(self, win):
        super().__init__()
        self.win, self.dialog = win, None
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.line, self.button = QLineEdit(), Word("", "change")
        self.button.setAutoDefault(False)
        self.button.clicked.connect(lambda _=False: self.open())
        lay.addWidget(self.line, 1)
        lay.addWidget(self.button)
        self.textChanged = self.line.textChanged
        self.line.textChanged.connect(lambda _t: self.say())
        self.retranslate(win.tr)

    def retranslate(self, tr):
        self.button.setText(tr("grow.button"))
        self.say()

    def say(self):
        """The formula in words on the hover."""
        self.line.setToolTip(gw.words(self.win.tr, self.line.text()) if gw.read(self.line.text()) else "")

    def text(self):
        return self.line.text()

    def setText(self, text):
        self.line.setText(text)

    def setPlaceholderText(self, text):
        self.line.setPlaceholderText(text)

    def open(self):
        self.dialog = GrowDialog(self.win, self.line.text(), self.line.setText)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog
