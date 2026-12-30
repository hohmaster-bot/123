"""Package 79b part A: the special widgets of the creation window: a folded section, the effects of the entry (the effect
editor on a list not saved yet), the uses and their recharge, the cost of an ability. Each box gives value() ->
{entry field: value}; an empty value removes the field (wp/app/create.compose)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QFormLayout, QHBoxLayout, QLabel, QLineEdit, QSpinBox,
                               QToolButton, QVBoxLayout, QWidget)

from wp.app import create as cr
from wp.app import effect_editor as ee
from wp.app import effect_text as et
from wp.app import gear_data as gd
from wp.ui import popups
from wp.ui.ns_button import Word
from wp.ui.flow_layout import FlowLayout

MANY = 100000                           # the spin box range (UI, not a rule)
TOP_CIRCLE = 9                          # the spin box range of a circle, circles 0-9 (UI, not a rule)
RESOURCES = ("mana", "spirit", "slots")
NONE, CHARGES, POOL, NEW = "", "charges", "pool", "grant"


class Section(QWidget):
    """A title that folds its rows; .form takes them."""

    def __init__(self, title, opened):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.button = QToolButton()
        self.button.setText(title)
        self.button.setCheckable(True)
        self.button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.button.setObjectName("section")
        lay.addWidget(self.button)
        self.body = QWidget()
        self.form = QFormLayout(self.body)
        self.form.setRowWrapPolicy(QFormLayout.WrapLongRows)      # package 99: a narrow window puts a field under its name, never a sideways bar
        lay.addWidget(self.body)
        self.button.toggled.connect(self._toggle)
        self.button.setChecked(opened)
        self._toggle(opened)

    def _toggle(self, on):
        self.button.setArrowType(Qt.DownArrow if on else Qt.RightArrow)
        self.body.setVisible(on)

    def opened(self):
        return self.button.isChecked()


class EffectsBox(QWidget):
    """The effects of one field, in words, with the button of the effect editor."""

    def __init__(self, win, field, rows, title):
        super().__init__()
        self.win, self.field, self.title = win, field, title
        self.rows = [dict(r) for r in rows or ()]
        self.start = [dict(r) for r in self.rows]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.text = QLabel()
        self.text.setWordWrap(True)
        lay.addWidget(self.text)
        bar = QHBoxLayout()
        self.button = Word(win.tr("create.effects_edit"), "change")
        self.button.clicked.connect(lambda _=False: self.open())
        bar.addWidget(self.button)
        bar.addStretch(1)
        lay.addLayout(bar)
        self.dialog = None
        self.show_rows()

    def show_rows(self):
        ch = self.win.session.character
        lines = [et.effect(self.win.tr, ch, e) for e in ee.draft_effects(self.rows)]
        self.text.setText("\n".join(lines) or self.win.tr("create.effects_none"))

    def set_rows(self, rows):
        self.rows = [dict(r) for r in rows]
        self.show_rows()

    def open(self):
        from wp.ui.effect_dialog import EffectDialog
        self.dialog = EffectDialog(self.win, draft=self)
        if not self.win.quiet:
            self.dialog.open()
        return self.dialog

    def value(self):
        return {self.field: [dict(r) for r in self.rows]}

    def changed(self):
        return self.rows != self.start


def recharge_box(tr, chosen, first=""):
    """The recharges, the chosen one selected (first: offered on top and chosen for a new entry)."""
    box = popups.Combo()
    order = sorted(gd.RECHARGES, key=lambda r: r != first) if first else gd.RECHARGES
    for r in order:
        box.addItem(tr("choice.usage.recharge." + r), r)
    box.setCurrentIndex(box.findData(chosen or first or gd.BY_HAND))
    return box


class UsageBox(QWidget):
    """How many uses and when they come back; 0 uses = no charges."""

    def __init__(self, tr, usage, first=""):
        super().__init__()
        self.old = dict(usage or {})
        row = FlowLayout(self)
        self.uses = QSpinBox()
        self.uses.setRange(0, MANY)
        self.uses.setValue(int(self.old.get("charges", 0)))
        self.recharge = recharge_box(tr, self.old.get("recharge", ""), first)
        self.back = QLabel(tr("create.usage_back"))
        row.addWidget(self.uses)
        row.addWidget(self.back)
        row.addWidget(self.recharge)

    def value(self):
        n = int(self.uses.value())
        if not n and not self.old.get("cooldown_rounds"):
            return {"usage": None}
        return {"usage": dict(self.old, charges=n, recharge=self.recharge.currentData())}


class CostBox(QWidget):
    """What using an ability costs: nothing, mana, spirit, slots of a circle, its own charges, a resource the character
    has, or a new own resource (made with the ability: a name and a maximum)."""

    def __init__(self, win, entry, spell=False):
        super().__init__()
        tr = win.tr
        self.old = dict(entry.get("use_cost") or {})
        self.entry = entry
        lay = QFormLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.kind = popups.Combo()
        for k in (NONE,) + (() if spell else RESOURCES) + (CHARGES,):     # package 80: a spell costs mana by default
            self.kind.addItem(tr("create.cost." + (k or ("mana_default" if spell else "none"))), (k, ""))
        ch = win.session.character
        for p in (ch.pools if ch is not None else ()):
            self.kind.addItem(tr("create.cost.pool", name=p.name), (POOL, p.pid))
        self.kind.addItem(tr("create.cost.grant"), (NEW, ""))
        lay.addRow(tr("create.cost.what"), self.kind)
        self.rows = {}
        self.amount = self._row(lay, tr, "amount", QSpinBox())
        self.amount.setRange(1, MANY)
        self.amount.setValue(int(self.old.get("amount", 1)))
        self.circle = self._row(lay, tr, "circle", QSpinBox())
        self.circle.setRange(0, TOP_CIRCLE)
        self.circle.setValue(int(self.old.get("circle", 1)))
        usage = dict(entry.get("usage") or {})
        self.charges = self._row(lay, tr, "charges", QSpinBox())
        self.charges.setRange(1, MANY)
        self.charges.setValue(int(usage.get("charges", 1)))
        grant = next((p for p in entry.get("pools") or () if p.get("id") == self.old.get("pool")), {})
        self.name = self._row(lay, tr, "name", QLineEdit(str(grant.get("name", ""))))
        self.name.setPlaceholderText(tr("create.cost.name_hint"))
        self.maximum = self._row(lay, tr, "max", QLineEdit(str(grant.get("max", ""))))
        self.recharge = self._row(lay, tr, "recharge", recharge_box(tr, grant.get("restore") or usage.get("recharge", "")))
        self.select(self.old.get("resource", ""), self.old.get("pool", ""))
        self.kind.currentIndexChanged.connect(lambda _=0: self.sync())
        self.sync()

    def _row(self, lay, tr, key, widget):
        label = QLabel(tr("create.cost." + key))
        lay.addRow(label, widget)
        self.rows[key] = (label, widget)
        return widget

    def select(self, resource, pool=""):
        for i in range(self.kind.count()):
            k, pid = self.kind.itemData(i)
            if k == resource and (k != POOL or pid == pool):
                self.kind.setCurrentIndex(i)
                return True
        return False

    def sync(self):
        k = self.kind.currentData()[0]
        shown = {"amount": k not in (NONE, CHARGES), "circle": k == "slots", "charges": k == CHARGES,
                 "name": k == NEW, "max": k == NEW, "recharge": k in (CHARGES, NEW)}
        for key, (label, widget) in self.rows.items():
            label.setVisible(shown[key])
            widget.setVisible(shown[key])

    def value(self):
        k, pid = self.kind.currentData()
        had = self.old.get("resource", "")
        out, cost = {}, None
        if k != NONE:
            cost = {"resource": k, "amount": int(self.amount.value())}
            if k == "slots":
                cost["circle"] = int(self.circle.value())
            if k == POOL:
                cost["pool"] = pid
        kept = [dict(p) for p in self.entry.get("pools") or () if not (had == NEW and p.get("id") == self.old.get("pool"))]
        if k == NEW:
            name = self.name.text().strip()
            if not name:
                cost = None
            else:
                slug = self.old.get("pool") if had == NEW else cr.pool_slug(name)
                cost["pool"] = slug
                text = self.maximum.text().strip()
                kept.append({"id": slug, "name": name, "max": int(text) if text.isdigit() else text or 0,
                             "restore": self.recharge.currentData()})
        out["use_cost"] = cost
        if k == NEW or had == NEW:
            out["pools"] = kept
        if k == CHARGES:
            out["usage"] = {"charges": int(self.charges.value()), "recharge": self.recharge.currentData()}
        elif had == CHARGES:
            out["usage"] = None
        return out
