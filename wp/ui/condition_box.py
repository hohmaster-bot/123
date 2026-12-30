"""The condition of an effect, chosen in words (package 99, stage 1): a row = what must be true, with its number, choice or own words; "And
also" adds a row. It speaks like a line of text: text() / setText() are the stored condition ("moved_ge:2"); untouched = given back exactly."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLineEdit, QSpinBox, QVBoxLayout, QWidget

from wp.app import condition_words as cw
from wp.ui import popups
from wp.ui.ns_button import Word

NONE = "@none"                         # "always"
RANGE = 999                            # the spin box range (UI, not a rule)


class Row(QWidget):
    def __init__(self, box, kind, arg):
        super().__init__()
        self.box, self.arg = box, arg
        tr = box.tr_
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.kind = popups.Combo()
        self.kind.addItem(tr("condition.always"), NONE)
        for k in cw.KINDS:
            self.kind.addItem(cw.pick_words(tr, k), k)
        if kind == cw.AS_IS:
            self.kind.addItem(tr("condition.as_is", text=arg), cw.AS_IS)
        self.choice, self.number, self.line = popups.Combo(), QSpinBox(), QLineEdit()
        self.number.setRange(-RANGE, RANGE)
        lay.addWidget(self.kind, 1)
        for w in (self.choice, self.number, self.line):
            lay.addWidget(w, 1)
        self.kind.setCurrentIndex(self.kind.findData(kind))
        self.put(kind, arg)
        self.kind.currentIndexChanged.connect(self.turned)
        self.choice.currentIndexChanged.connect(lambda _=0: box.touch())
        self.number.valueChanged.connect(lambda _=0: box.touch())
        self.line.textChanged.connect(lambda _="": box.touch())

    def put(self, kind, arg):
        """The fields of this kind with the argument in them."""
        picks = cw.choices(self.box.tr_, self.box.character(), kind)
        counted = kind in cw.NUMBER or kind == cw.POOL
        pid, n = cw.pool_of(arg) if kind == cw.POOL else ("", None)
        self.choice.blockSignals(True)
        self.choice.clear()
        chosen = kind in (cw.POOL, cw.STANCE, cw.WEARS)
        if chosen:
            now = pid if kind == cw.POOL else arg
            for value, name in picks:
                self.choice.addItem(name, value)
            if now and self.choice.findData(now) < 0:
                self.choice.addItem(now, now)
            self.choice.setCurrentIndex(max(0, self.choice.findData(now)))
        self.choice.blockSignals(False)
        for w, on in ((self.choice, chosen), (self.number, counted), (self.line, kind in cw.TYPED)):
            w.setVisible(on)
        if counted:
            self.number.setValue(n if n is not None else int(arg) if str(arg).lstrip("-").isdigit() else 1)
        self.line.setText(arg if kind in cw.TYPED else "")

    def turned(self, _i=0):
        kind = self.kind.currentData()
        self.put(kind, "")
        self.box.touch()

    def value(self):
        """(kind, argument), or None: always."""
        kind = self.kind.currentData()
        if kind == NONE:
            return None
        if kind == cw.AS_IS:
            return kind, self.arg
        if kind == cw.POOL:
            return kind, "%s:%d" % (self.choice.currentData() or "", self.number.value())
        if kind in cw.NUMBER:
            return kind, str(self.number.value())
        if kind in (cw.STANCE, cw.WEARS):
            return kind, str(self.choice.currentData() or "")
        return kind, self.line.text().strip() if kind in cw.TYPED else ""


class ConditionBox(QWidget):
    textChanged = Signal(str)

    def __init__(self, tr, session, text=""):
        super().__init__()
        self.tr_, self.session = tr, session
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.rows, self.stored, self.touched = [], "", False
        self.more = Word(tr("condition.more"), "add")
        self.more.setAutoDefault(False)
        self.more.clicked.connect(lambda _=False: self.add())
        self.lay.addWidget(self.more, 0, Qt.AlignLeft)
        self.setText(text)

    def character(self):
        return self.session.character

    def retranslate(self, tr):
        self.tr_ = tr
        now, touched, stored = self.text(), self.touched, self.stored
        self.more.setText(tr("condition.more"))
        self.setText(now)
        self.touched, self.stored = touched, stored

    def add(self, kind=NONE, arg=""):
        row = Row(self, kind, arg)
        self.rows.append(row)
        self.lay.insertWidget(self.lay.count() - 1, row)
        self.more.setVisible(any(r.value() is not None for r in self.rows))
        return row

    def touch(self):
        self.touched = True
        self.more.setVisible(any(r.value() is not None for r in self.rows))
        self.textChanged.emit(self.text())

    def setText(self, text):
        for r in self.rows:
            self.lay.removeWidget(r)
            r.hide()
            r.setParent(None)
            r.deleteLater()
        self.rows = []
        self.stored, self.touched = str(text or ""), False
        for kind, arg in cw.parts(text) or ((NONE, ""),):
            self.add(kind, arg)

    def text(self):
        if not self.touched:
            return self.stored
        return cw.join(v for v in (r.value() for r in self.rows) if v is not None)

    def clear(self):
        self.setText("")
