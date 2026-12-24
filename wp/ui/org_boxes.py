"""Package 84 part A1: the lines of an own organisation in the creation window - the condition as text, effects and / or
text, one reminder at the end of a fight or one button, the chance for the end of a mission. A box like the ones of
group_boxes.py: value() -> {"lines": rows}."""
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel, QLineEdit, QSpinBox,
                               QVBoxLayout)

from wp.model.org_types import BUTTONS
from wp.ui import components as cp
from wp.ui import create_boxes as cb
from wp.ui.dialog_size import SizedDialog
from wp.ui.group_boxes import RowsBox, _text_edit

AMOUNT_MAX = 9999                       # the widest number of the field (UI, not a rule)
PERCENT = 100
REMIND = "combat_end"


class OrgLineForm(SizedDialog, QDialog):
    """One line of an organisation. OK hands the row back."""

    def __init__(self, win, row, done):
        super().__init__(win)
        tr = self.tr_ = win.tr
        self.row, self.done_row = dict(row or {}), done
        self.setWindowTitle(tr("create.orgline.title"))
        outer = QVBoxLayout(self)
        form = QFormLayout()
        outer.addLayout(form)
        self.condition = QLineEdit(str(self.row.get("condition", "")))
        self.condition.setPlaceholderText(tr("create.orgline.condition_hint"))
        form.addRow(tr("create.orgline.condition"), self.condition)
        self.text = _text_edit(self.row.get("text", ""))
        form.addRow(tr("create.row.text"), self.text)
        self.effects = cb.EffectsBox(win, "effects", self.row.get("effects", ()), tr("create.row.effects"))
        form.addRow(tr("create.row.effects"), self.effects)
        self.button = QComboBox()
        for key in BUTTONS:
            self.button.addItem(tr("create.orgline.button." + (key or "none")), key)
        self.button.setCurrentIndex(max(0, self.button.findData(self.row.get("button", ""))))
        form.addRow(tr("create.orgline.button"), self.button)
        self.amount = QSpinBox()
        self.amount.setRange(0, AMOUNT_MAX)
        self.amount.setValue(int(self.row.get("amount", 0)))
        form.addRow(tr("create.orgline.amount"), self.amount)
        first = (tuple(self.row.get("triggers") or ()) or ({},))[0]
        self.remind = QLineEdit(str(first.get("text", "")))
        self.remind.setPlaceholderText(tr("create.line.remind_hint"))
        form.addRow(tr("create.orgline.remind"), self.remind)
        self.chance = QSpinBox()
        self.chance.setRange(0, PERCENT)
        self.chance.setSuffix(" %")
        self.chance.setValue(int(self.row.get("chance", 0)))
        form.addRow(tr("create.orgline.chance"), self.chance)
        outer.addStretch(1)
        self.message = QLabel()
        self.message.setObjectName("message")
        outer.addWidget(self.message)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.button(QDialogButtonBox.Ok).setText(tr("dialog.ok"))
        box.button(QDialogButtonBox.Cancel).setText(tr("dialog.cancel"))
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        outer.addWidget(box)
        self.setup_size(win, "group_row")

    def values(self):
        lid = self.row.get("lid") or ""
        button = self.button.currentData()
        out = dict(self.row, lid=lid, condition=self.condition.text().strip(), text=self.text.toPlainText().strip(),
                   effects=self.effects.value()["effects"], button=button, amount=self.amount.value(),
                   chance=self.chance.value())
        rows = [dict(t) for t in self.row.get("triggers") or ()]
        remind = self.remind.text().strip()
        if remind:
            head = dict(rows[0] if rows else {}, tid=(rows[0].get("tid") if rows else "") or "t1", event=REMIND,
                        text=remind)
            if button:                    # the reminder carries the button of the line
                head.update(action="run_command", target="org_press", params={"lid": lid})
            rows = [head] + rows[1:]
        else:
            rows = rows[1:]
        out["triggers"] = rows
        return out

    def accept(self):
        if not self.condition.text().strip():
            cp.say(self.message, self.tr_("create.orgline.condition_needed"), cp.ERROR)
            return
        if self.done_row(self.values()) is False:
            return
        super().accept()


class OrgLinesBox(RowsBox):
    field, form_class, add_key = "lines", OrgLineForm, "create.orgline.add"
    group = ""

    def line(self, row):
        parts = [str(row.get("condition", "")), str(row.get("text", ""))]
        if row.get("chance"):
            parts.append(self.win.tr("create.orgline.chance") + ": %d %%" % int(row["chance"]))
        return parts

    def _named(self, row):
        """Every line has an id of its own (the ticks of the card name it)."""
        if not row.get("lid"):
            used = {str(r.get("lid")) for r in self.rows}
            n = next(i for i in range(1, len(used) + 2) if "l%d" % i not in used)
            row["lid"] = "l%d" % n
            for t in row.get("triggers") or ():
                if t.get("params") is not None:
                    t["params"] = {"lid": row["lid"]}
        return row

    def _append(self, row):
        super()._append(self._named(row))
