"""The form of an own ability (package 52; package 83 A8: the level, and under "More" the kind, the effects, the uses,
an own resource, the price of the button, "show when a fight starts", a price in training). The same form on the tab
"Class" and in the creation window; its params go to the command add_own_ability."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QDialog, QFormLayout, QLineEdit, QPlainTextEdit,
                               QScrollArea, QSpinBox, QVBoxLayout, QWidget)

from wp.app import gear_data as cc
from wp.ui.create_boxes import EffectsBox, Section, recharge_box
from wp.ui.dialog_size import SizedDialog
from wp.ui.press_status_box import PressStatusBox
from wp.ui.strike_box import StrikeBox
from wp.ui import ok_box
from wp.ui import popups

CHARGES_MAX = 1000                     # the spin box range (an input limit, not a rule)
LEVELS = 20                            # the levels of a class (the class tables' length)
TOP_CIRCLE = 9                         # the spin box range of a metamagic rise (UI)
PERCENT = 100                          # the default damage percent of an own metamagic (no change)
TEXT_ROWS = 4                          # the height of the text box (UI)
PRICES = ("", "resource", "balance", "spirit", "mana")   # "" = a use, if the ability has uses


def _spin(value=0, low=0, high=CHARGES_MAX):
    box = QSpinBox()
    box.setRange(low, high)
    box.setValue(int(value))
    return box


def _choice(tr, key, values, chosen):
    box = popups.Combo()
    for v in values:
        box.addItem(tr(key + (v or "none")), v)
    box.setCurrentIndex(max(0, box.findData(chosen)))
    return box


class OwnAbilityDialog(SizedDialog, QDialog):
    SHARE = 0.8

    def __init__(self, win, tr, params=None):
        super().__init__(win)
        p = dict(params or {})
        self.setWindowTitle(tr("class_tab.own_title"))
        outer = QVBoxLayout(self)
        area, page = QScrollArea(), QWidget()
        area.setWidgetResizable(True)
        area.setFrameShape(QScrollArea.NoFrame)
        area.setWidget(page)
        outer.addWidget(area, 1)
        lay = QVBoxLayout(page)
        short = QFormLayout()
        self.title = QLineEdit(p.get("title", ""))
        self.level = _spin(p.get("level") or 1, 1, LEVELS)
        self.text = QPlainTextEdit(p.get("text", ""))
        self.text.setFixedHeight(self.text.fontMetrics().lineSpacing() * (TEXT_ROWS + 1))
        for key, w in (("name", self.title), ("level", self.level), ("text", self.text)):
            short.addRow(tr("class_tab.own." + key), w)
        lay.addLayout(short)
        used = any(p.get(k) not in (None, "", 0, (), [], default) for k, default in (
            ("mode", "permanent"), ("effects", None), ("charges_max", None), ("resource_name", None),
            ("at_start", False), ("moves", False), ("cost", None), ("number_formula", None), ("metamagic_circles", None)))
        self.more = Section(tr("class_tab.own.more"), used)
        lay.addWidget(self.more)
        self.extra = Section(tr("class_tab.own.strike"), bool(p.get("strike")))        # package 88
        self.strike = StrikeBox(win, p.get("strike") or {})
        self.extra.form.addRow(self.strike)
        lay.addWidget(self.extra)
        self.gives_part = Section(tr("press_status.title"), bool(p.get("gives")))       # package 99: only a button gives one
        self.gives = PressStatusBox(win, p.get("gives") or {})
        self.gives_part.form.addRow(self.gives)
        lay.addWidget(self.gives_part)
        lay.addStretch(1)
        gap = lay.contentsMargins().left() + lay.contentsMargins().right()
        self.mode = _choice(tr, "class_tab.mode.", cc.MODES, p.get("mode", "permanent"))
        self.effects = EffectsBox(win, "effects", p.get("effects", ()), tr("class_tab.own_title"))
        self.charges = _spin(p.get("charges_max", 0))
        self.recharge = recharge_box(tr, p.get("recharge", ""), "long_rest")
        self.resource_name = QLineEdit(p.get("resource_name", ""))
        self.resource_max = QLineEdit(str(p.get("resource_max", "")))
        self.resource_restore = recharge_box(tr, p.get("resource_restore", ""), "long_rest")
        self.price = _choice(tr, "class_tab.price.", PRICES, p.get("price", ""))
        self.price_amount = _spin(p.get("price_amount", 1), 1)
        self.at_start = QCheckBox(tr("class_tab.own.at_start"))
        self.at_start.setChecked(bool(p.get("at_start")))
        self.moves = QCheckBox(tr("class_tab.own.moves"))        # package 87A M3
        self.moves.setChecked(bool(p.get("moves")))
        self.cost = _spin(p.get("cost", 0))
        self.number_name = QLineEdit(p.get("number_name", ""))
        self.number_formula = QLineEdit(p.get("number_formula", ""))
        self.meta_circles = _spin(p.get("metamagic_circles", 0), 0, TOP_CIRCLE)    # package 54
        self.meta_effect = QLineEdit(p.get("metamagic_effect", ""))
        self.meta_pct = _spin(p.get("metamagic_damage_percent", PERCENT))
        for key, w in (("mode", self.mode), ("effects", self.effects), ("charges", self.charges),
                       ("recharge", self.recharge), ("resource_name", self.resource_name),
                       ("resource_max", self.resource_max), ("resource_restore", self.resource_restore),
                       ("price", self.price), ("price_amount", self.price_amount), ("", self.at_start), ("", self.moves),
                       ("cost", self.cost), ("number_name", self.number_name),
                       ("number_formula", self.number_formula), ("meta_circles", self.meta_circles),
                       ("meta_effect", self.meta_effect), ("meta_pct", self.meta_pct)):
            self.more.form.addRow(tr("class_tab.own." + key) if key else "", w)
        self.mode.currentIndexChanged.connect(lambda _=0: self.sync())
        self.price.currentIndexChanged.connect(lambda _=0: self.sync())
        self.sync()
        box = ok_box.buttons(tr, "save")
        box.accepted.connect(self.accept)
        box.rejected.connect(self.reject)
        outer.addWidget(box)
        area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)      # as wide as the unfolded rows need
        area.setMinimumWidth(max(page.sizeHint().width(), self.more.body.sizeHint().width() + gap)
                             + area.verticalScrollBar().sizeHint().width())
        self.setup_size(win, "own_ability")

    def sync(self):
        """A price only for a button; its amount only for a counted price."""
        button = self.mode.currentData() == "active"
        self.gives_part.setVisible(button)
        for w, on in ((self.price, button), (self.price_amount, button and self.price.currentData() != "")):
            w.setEnabled(on)

    def params(self):
        return {"title": self.title.text().strip(), "level": self.level.value(), "text": self.text.toPlainText(),
                "mode": self.mode.currentData(), "effects": self.effects.value()["effects"],
                "charges_max": self.charges.value(), "recharge": self.recharge.currentData(),
                "resource_name": self.resource_name.text().strip(), "resource_max": self.resource_max.text().strip(),
                "resource_restore": self.resource_restore.currentData(),
                "price": self.price.currentData() if self.mode.currentData() == "active" else "",
                "price_amount": self.price_amount.value(), "at_start": self.at_start.isChecked(), "moves": self.moves.isChecked(),
                "cost": self.cost.value(),
                "number_name": self.number_name.text().strip(), "number_formula": self.number_formula.text().strip(),
                "metamagic_circles": self.meta_circles.value(), "metamagic_effect": self.meta_effect.text().strip(),
                "metamagic_damage_percent": self.meta_pct.value(), "strike": self.strike.value()["strike"],
                "gives": self.gives.value()["use_status"] if self.mode.currentData() == "active" else None}
