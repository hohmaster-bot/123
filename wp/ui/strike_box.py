"""The fields of a switch of the damage (package 87A M6; model/strike.py) in the form of a status: what it does with the
damage, its price, what it gives, which attacks it fits. An empty field says nothing; parts of a newer version stay."""
from PySide6.QtWidgets import QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLineEdit, QSpinBox, QWidget

from wp.app import strikes as st

MANY = 1000                            # the range of a number field (UI, not a rule)
NUMBERS = ("flat", "hit", "action_back", "morale", "cost_balance", "cost_spirit", "cost_mana")


class StrikeBox(QWidget):
    field = "strike"

    def __init__(self, win, value):
        super().__init__()
        tr, self.old = win.tr, dict(value or {})
        form = QFormLayout(self)
        form.setContentsMargins(0, 0, 0, 0)
        form.setRowWrapPolicy(QFormLayout.WrapLongRows)
        self.ticks = {k: QCheckBox(tr("strike.form." + k)) for k in ("max", "double")}
        for k, box in self.ticks.items():
            box.setChecked(bool(self.old.get(k)))
            form.addRow(box)
        self.numbers = {}
        for k in NUMBERS:
            box = self.numbers[k] = QSpinBox()
            box.setRange(-MANY if k in ("flat", "hit", "morale") else 0, MANY)
            box.setValue(int(self.old.get(k) or 0) if not isinstance(self.old.get(k), str) else 0)      # a formula stays as it is
        self.dice = QLineEdit(str(self.old.get("dice") or ""))
        self.dice.setPlaceholderText("1d8")
        self.type = QComboBox()
        self.type.addItem(tr("special.form.no_type"), "")
        for t in st.damage_types():
            self.type.addItem(tr("damage_type." + t), t)
        self.type.setCurrentIndex(max(0, self.type.findData(self.old.get("type") or "")))
        more = QWidget()
        row = QHBoxLayout(more)
        row.setContentsMargins(0, 0, 0, 0)
        for w in (self.dice, self.numbers["flat"], self.type):
            row.addWidget(w)
        form.addRow(tr("strike.form.add"), more)
        self.formulas = {}
        for k, hint in (("dice_count", "level / 2"), ("dice_size", "at(moves + 1, 4, 6, 8, 12)")):       # package 88
            box = self.formulas[k] = QLineEdit(str(self.old.get(k) or ""))
            box.setPlaceholderText(hint)
            form.addRow(tr("strike.form." + k), box)
        for k in NUMBERS[1:]:
            form.addRow(tr("strike.form." + k), self.numbers[k])
        self.kind = QComboBox()
        for k in ("",) + st.KINDS:
            self.kind.addItem(tr("strike.form.kind." + (k or "any")), k)
        kinds = self.old.get("kinds") or ()
        self.kind.setCurrentIndex(max(0, self.kind.findData(kinds[0] if len(kinds) == 1 else "")))
        form.addRow(tr("strike.form.kinds"), self.kind)
        self.free = QCheckBox(tr("strike.form.free"))
        self.free.setChecked(not self.old.get("not_free"))
        form.addRow(self.free)
        self.condition = QLineEdit(str(self.old.get("condition") or ""))
        self.condition.setToolTip(tr("effects.form.condition_tip"))
        self.condition.setPlaceholderText("moved_ge:2")
        form.addRow(tr("strike.form.condition"), self.condition)
        self.text = QLineEdit(str(self.old.get("text") or ""))
        form.addRow(tr("strike.form.text"), self.text)
        self.start = self._read()

    def _read(self):
        out = {k: b.isChecked() for k, b in self.ticks.items()}
        out.update({k: b.value() for k, b in self.numbers.items()})
        out.update({k: b.text().strip() for k, b in self.formulas.items()}, not_free=not self.free.isChecked())
        out.update(dice=self.dice.text().strip(), type=self.type.currentData(), condition=self.condition.text().strip(),
                   text=self.text.text().strip(), kinds=[self.kind.currentData()] if self.kind.currentData() else [])
        return out

    def value(self):
        now, out = self._read(), dict(self.old)
        for k, v in now.items():
            if v != self.start[k]:
                out[k] = v
        return {self.field: {k: v for k, v in out.items() if v not in (False, 0, "", [], None)}}
