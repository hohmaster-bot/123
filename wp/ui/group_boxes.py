"""Package 79b part B: what a weapon group / combat style brings, in the creation window (RULES/combat.md "What a combat
STYLE can give"): the list of maneuvers with a small form for one maneuver, the list of stances. Resources are the
ordinary table "pools". Every box gives value() -> {catalog entry field: rows}."""
from PySide6.QtWidgets import (QCheckBox, QComboBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QPlainTextEdit,
                               QPushButton, QSpinBox, QVBoxLayout, QWidget)

from wp.app import create as cr
from wp.app import effect_editor as ee
from wp.app import effect_text as et
from wp.ui import components as cp
from wp.ui import create_boxes as cb
from wp.ui.dialogs import _Base

NUMBERS = ("to_hit", "damage", "cost_actions", "cost_balance", "cost_spirit", "cost_reactions")
SIGNED = ("to_hit", "damage")
MANY = 100000                           # the spin box range (UI, not a rule)
TEXT_ROWS = 4                           # the height of a text field in lines (UI, not a rule)
LIST_ROWS = 6                           # how many rows a list shows before it scrolls (UI, not a rule)
FIRST_LEVEL = 1


def _text_edit(text):
    box = QPlainTextEdit(str(text or ""))
    box.setTabChangesFocus(True)
    box.setFixedHeight(box.fontMetrics().lineSpacing() * TEXT_ROWS)
    return box


class StanceForm(_Base):
    """One stance: the name, the text, its effects (a maneuver adds its level and numbers). OK hands the row back."""
    title_key = "create.stance.title"
    text_key = "text"

    def __init__(self, win, row, done, title=""):
        tr = win.tr
        super().__init__(win, title or tr(self.title_key), tr)
        self.win, self.row, self.done_row = win, dict(row or {}), done
        self.name = QLineEdit(str(self.row.get("name", "")))
        self.form.addRow(tr("create.row.name"), self.name)
        self.text = _text_edit(self.row.get(self.text_key, ""))
        self.form.addRow(tr("create.row.text"), self.text)
        self.more(tr)
        self.effects = cb.EffectsBox(win, "effects", self.row.get("effects", ()), tr("create.row.effects"))
        self.form.addRow(tr("create.row.effects"), self.effects)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.form.addRow(self.message)
        self.setup_size(win, "group_row")

    def more(self, tr):
        pass

    def values(self):
        out = dict(self.row, name=self.name.text().strip())
        out[self.text_key] = self.text.toPlainText().strip()
        out["effects"] = self.effects.value()["effects"]
        return out

    def accept(self):
        if not self.name.text().strip():
            cp.say(self.message, self.tr_("form.name_needed"), cp.ERROR)
            return
        if self.done_row(self.values()) is False:
            return
        super().accept()


class ManeuverForm(StanceForm):
    title_key = "create.maneuver.title"
    text_key = "description"

    def more(self, tr):
        self.level = QComboBox()
        self.level.addItem(tr("create.maneuver.at_once"), 0)
        for n in range(1, cr.GROUP_LEVELS + 1):
            self.level.addItem(tr("mastery.level.%d" % n), n)
        self.level.setCurrentIndex(max(0, self.level.findData(int(self.row.get("level", FIRST_LEVEL)))))
        self.form.addRow(tr("create.maneuver.level"), self.level)
        self.numbers = {}
        for key in NUMBERS:
            box = QSpinBox()
            box.setRange(-MANY if key in SIGNED else 0, MANY)
            box.setValue(int(self.row.get(key, 0)))
            self.form.addRow(tr("create.maneuver." + key), box)
            self.numbers[key] = box
        self.attack = QCheckBox(tr("create.maneuver.counts_attack"))     # package 80: a group's maneuver has tags
        self.attack.setChecked(self.row.get("counts_attack") is not False)
        self.form.addRow(self.attack)
        self.unarmed = QCheckBox(tr("create.maneuver.unarmed"))
        self.unarmed.setChecked(bool(self.row.get("unarmed", False)))
        self.form.addRow(self.unarmed)

    def values(self):
        out = super().values()
        out.update({k: int(b.value()) for k, b in self.numbers.items()})
        out["level"] = self.level.currentData()
        out["unarmed"] = self.unarmed.isChecked()
        if not self.attack.isChecked():
            out["counts_attack"] = False
        else:
            out.pop("counts_attack", None)
        return out


class RowsBox(QWidget):
    """A list of rows with add / change / remove; the rows are kept until the entry is saved."""
    field, form_class, add_key = "", None, ""

    def __init__(self, win, rows):
        super().__init__()
        self.win = win
        self.rows = [dict(r) for r in rows or ()]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.list = QListWidget()
        self.list.itemDoubleClicked.connect(lambda _=None: self.change())
        lay.addWidget(self.list)
        bar = QHBoxLayout()
        self.add_button = cp.by_key(QPushButton(win.tr(self.add_key)), "add")
        self.change_button = cp.by_key(QPushButton(win.tr("create.row.change")), "change")
        self.remove_button = cp.by_key(QPushButton(win.tr("create.row.remove")), "delete")
        for button, fn in ((self.add_button, self.add), (self.change_button, self.change),
                           (self.remove_button, self.remove)):
            button.clicked.connect(lambda _=False, f=fn: f())
            bar.addWidget(button)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.dialog = None
        self.show_rows()

    def line(self, row):
        parts = [str(row.get("name", ""))]
        effects = [et.effect(self.win.tr, self.win.session.character, e) for e in ee.draft_effects(row.get("effects", ()))]
        return parts + effects

    def show_rows(self):
        self.list.clear()
        for row in self.rows:
            self.list.addItem("; ".join(x for x in self.line(row) if x))
        shown = min(max(len(self.rows), 1), LIST_ROWS)
        self.list.setFixedHeight(self.list.fontMetrics().height() * (shown + 1) + self.list.frameWidth() + self.list.frameWidth())
        self.change_button.setEnabled(bool(self.rows))
        self.remove_button.setEnabled(bool(self.rows))

    def _open(self, row, done):
        self.dialog = self.form_class(self.win, row, done)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog

    def add(self):
        return self._open({}, self._append)

    def _append(self, row):
        self.rows.append(row)
        self.show_rows()

    def current(self):
        i = self.list.currentRow()
        return i if 0 <= i < len(self.rows) else 0 if self.rows else -1

    def change(self):
        i = self.current()
        if i < 0:
            return None

        def put(row):
            self.rows[i] = row
            self.show_rows()
        return self._open(self.rows[i], put)

    def remove(self):
        i = self.current()
        if i >= 0:
            del self.rows[i]
            self.show_rows()

    def value(self):
        return {self.field: [dict(r) for r in self.rows]}


class ManeuversBox(RowsBox):
    field, form_class, add_key = "granted_maneuvers", ManeuverForm, "create.maneuver.add"

    def line(self, row):
        tr = self.win.tr
        out = super().line(row)
        level = int(row.get("level", 0))
        if level:
            out.insert(1, tr("create.maneuver.from", level=tr("mastery.level.%d" % level)))
        for key in NUMBERS:
            n = int(row.get(key, 0))
            if n:
                out.append("%s %s" % (tr("create.maneuver." + key), "%+d" % n if key in SIGNED else n))
        return out


class StancesBox(RowsBox):
    field, form_class, add_key = "stances", StanceForm, "create.stance.add"


BOXES = {"@maneuvers": ManeuversBox, "@stances": StancesBox}


def box(win, key, values):
    cls = BOXES[key]
    return cls(win, values.get(cls.field, ()))
