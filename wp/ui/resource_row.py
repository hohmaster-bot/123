"""One resource of the RESOURCES block (package 33; package 70, stage 4: UI/DESIGN_SYSTEM.md 10.8, 12.3).

Row: the label (a colour marker in the colour of the flask in the dark themes; mana: the overload chip), the value "cur /
max" (over the max in the warning colour, never clamped), the horizontal tube (wp/ui/tube.py) with -1 / +1 beside it and
the other buttons under it. compact = one line: the name, the thin bar with its number, -1 / +1. The numbers of the data
file data/resources.json are UI numbers. Nothing is computed here; the commands run through the block."""
import io
import json
import os

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from wp.app import pool_texts as pt
from wp.i18n import numbers as num
from wp.theme import qss
from wp.ui.skins.sheet import Sheet
from wp.ui import account_block as ab
from wp.ui import components as cp
from wp.ui import tube_logic as tl
from wp.ui.flow_layout import FlowLayout
from wp.ui.tube import Tube, color

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "resources.json")
POOL = "pool"
HP = "hp"
MANA = "mana"
OVERLOAD = "overload"
BALANCE = "balance"
ENERGY_BUTTON = "restore_energy"          # package 47: shown only where the rule set has the energy
VALUE_NAMES = {True: ("value_main", "over_main"), False: ("value", "over_max")}   # the HP number is the biggest (12.2)
LOUD_NAMES = ("value_loud", "over_loud")       # package 70 (the owner): larger numbers, only in the dark themes
MARKER = 10                            # px at 100 %: the colour marker before a name
ROW_GAP = 2                            # px between the label, the tube and the buttons of one row


def load(path=DATA):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


RES = load()


class ClickLabel(QLabel):
    """A text that is clicked; never smaller than the least click area (package 67, addendum 7)."""
    clicked = Signal()
    asked = Signal()                   # the right button (package 74)
    LEAST = int(qss.load_shell()["min_target"])

    def minimumSizeHint(self):
        return super().minimumSizeHint().expandedTo(QSize(self.LEAST, self.LEAST))

    def sizeHint(self):
        return super().sizeHint().expandedTo(QSize(self.LEAST, self.LEAST))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit()
        elif event.button() == Qt.RightButton:
            self.asked.emit()
        super().mouseReleaseEvent(event)


def _repolish(w, name):
    if w.objectName() != name:
        w.setObjectName(name)
        w.style().unpolish(w)
        w.style().polish(w)


class Row(QWidget):
    """One resource: label (+ chip), value text, tube, buttons."""

    def __init__(self, block, rid, kind, name="", compact=False):
        super().__init__()
        self.loud = False
        self.block, self.rid, self.kind, self.name, self.compact = block, rid, kind, name, compact
        self.data = {"current": 0, "max": 0, "over_max": False}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(ROW_GAP)
        top = QHBoxLayout()
        self.marker = QFrame(self)         # package 70 (the owner, the dark themes): the colour of the flask
        self.marker.setObjectName("marker")
        self.marker.hide()
        self.label = QLabel(self)
        self.label.setObjectName("" if compact else "row_label")
        self.label.setWordWrap(True)
        self.chip = QLabel(self)
        self.chip.setObjectName("chip")
        self.chip.setVisible(rid == MANA)
        self.value = ClickLabel(self)
        self.value.setObjectName("value")
        self.value.clicked.connect(lambda: block.press_value(self.rid))      # the max: its sources (package 34)
        self.value.asked.connect(lambda: block.open_sources(self.rid))       # HP: by the right button (package 74)
        self.value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.mark = QLabel(self)           # package 67: the pools and the pain look alike to a colour-blind eye: a sign
        self.mark.setObjectName("mark")
        self.mark.setText(cp.mark(POOL))
        self.mark.setVisible(kind == POOL)
        if not compact:
            top.addWidget(self.marker)
            top.addWidget(self.mark)
            top.addWidget(self.label, 1)
            top.addWidget(self.chip)
            top.addWidget(self.value)
        self.tube = Tube(rid, RES["tokens"].get(kind, POOL))
        self.tube.clicked.connect(block.open_editor)
        self.line = QHBoxLayout()          # the tube with -1 / +1 beside it
        if compact:                        # one line: the name, the thin bar with the number, -1 / +1
            self.line.addWidget(self.marker)
            self.line.addWidget(self.mark)
            self.line.addWidget(self.label, 1)
        self.line.addWidget(self.tube, 1)
        self.buttons = FlowLayout()        # the other buttons: a long row wraps, no word is cut
        self.button_widgets = {}
        for b in RES["buttons"].get(kind, ()):
            w = cp.by_key(QPushButton(self), b)
            w.clicked.connect(lambda _=False, b=b: block.press(self.rid, b))
            self.button_widgets[b] = w
            (self.line if b in RES["beside"] else self.buttons).addWidget(w)
        self.custom, self.actions, self.action_widgets = {}, (), []
        self.auto, self.auto_rows = None, ()
        if compact:
            self.value.hide()
            self.chip.hide()
        else:
            lay.addLayout(top)
        lay.addLayout(self.line)
        self.under = QWidget(self)         # no buttons under the tube = no place for them
        self.under.setLayout(self.buttons)
        lay.addWidget(self.under)
        self.hint = Sheet(self)          # "no sources - editor mode: click to add" (package 35 P1, hints system)
        self.hint.setObjectName("hint")
        hl = QHBoxLayout(self.hint)
        hl.setContentsMargins(0, 0, 0, 0)
        self.hint_text = ClickLabel(self.hint)
        self.hint_text.setWordWrap(True)
        self.hint_text.clicked.connect(lambda: block.open_sources(self.rid))
        self.hint_button = cp.by_key(QPushButton(self.hint), "understood")
        self.hint_button.clicked.connect(block.dismiss_hint)
        hl.addWidget(self.hint_text, 1)
        hl.addWidget(self.hint_button)
        self.hint.hide()
        lay.addWidget(self.hint)

    def set_custom(self, buttons, session):
        for bid in [b for b in self.custom if b not in dict(buttons)]:
            self.custom.pop(bid).deleteLater()
        for bid, label in buttons:
            if bid not in self.custom:
                w = QPushButton(self)
                w.setObjectName("small")
                w.clicked.connect(lambda _=False, bid=bid: self.block.quick(bid))
                self.custom[bid] = w
                self.buttons.addWidget(w)
            self.custom[bid].setText(label)
        self.show_under()

    def set_actions(self, pid, acts):
        """Package 68: one button per action of the resource (two for a both-ways transfer)."""
        tr = self.block.tr
        want = ab.directions(acts)
        names = [pt.label(tr, a, back) for a, back in want]
        if [b.text() for b in self.action_widgets] != names:
            for b in self.action_widgets:
                b.hide()
                b.hide()
                b.setParent(None)
                b.deleteLater()
            self.action_widgets = [ab.small_button(self, n, lambda i=i: self._act(pid, i)) for i, n in enumerate(names)]
            for b in self.action_widgets:
                self.buttons.addWidget(b)
        self.actions = want
        for b, (a, back) in zip(self.action_widgets, want):
            b.setToolTip(pt.action_line(tr, a, back))
        self.show_under()

    def set_auto(self, pid, rows):
        """Package 88: the button of the rules by which the resource moves by itself."""
        if rows and self.auto is None:
            self.auto = ab.small_button(self, "", lambda: self.open_rules(pid), "pool_rules")
            self.buttons.addWidget(self.auto)
        if self.auto is not None:
            self.auto_rows = rows
            self.auto.setText(self.block.tr("pool.rules"))
            self.auto.setToolTip(self.block.tr("pool.rules_tip"))
            self.auto.setVisible(bool(rows))
        self.show_under()

    def open_rules(self, pid):
        return ab.rules_menu(self.block, self.block.tr, self.block.win, pid, self.auto_rows, self.auto)

    def show_under(self):
        self.under.setVisible(any(not self.buttons.itemAt(i).widget().isHidden() for i in range(self.buttons.count())))

    def set_loud(self, on, colors, scale):
        """Package 70 (the owner: "the dark theme is too dull"): the marker, bold names, larger numbers; a light theme
        stays as it was."""
        self.loud = bool(on)
        self.marker.setVisible(self.loud)
        if self.loud:
            side = int(MARKER * scale)
            self.marker.setFixedSize(side, side)
            self.marker.setStyleSheet("background-color: %s; border-radius: %dpx;" % (
                color(colors.get(self.tube.token)).name(), side // 4))
        if self.compact:
            _repolish(self.label, "row_label" if self.loud else "")

    def _act(self, pid, i):
        act, back = self.actions[i]
        return ab.press_action(self.block, pid, act, back)

    def show_data(self, data, tr, overload=0, temp=0, step=0, temp_step=0):
        self.data = dict(data)
        cur, mx = int(data["current"]), int(data["max"])
        self.setEnabled(not data.get("idle"))              # package 87C: a counter of a combat is grey outside of one
        self.label.setText(self.name or tr("resource." + self.rid))
        self.value.setText(num.of(cur, mx))
        names = LOUD_NAMES if self.loud and self.rid != HP else VALUE_NAMES[self.rid == HP]
        _repolish(self.value, names[bool(tl.over_max(cur, mx))])
        if self.rid == MANA:
            self.chip.setText(tr("resources.overload", n=int(overload)))
        self.tube.set_values(cur, mx, temp, step, temp_step)
        for b, w in self.button_widgets.items():
            w.setText(tr("resources.button." + b))
            if b == "damage_to_balance":           # package 93 4.2: a parry with a weapon goes into the weapon
                w.setToolTip(tr("resources.hint.damage_to_balance"))
