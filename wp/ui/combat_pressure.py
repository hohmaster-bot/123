"""The combat pressure control of the combat tab (package 58, GP20; RULES/races.md "Combat pressure" = the morale
scale of defense.md "Morale (battle)"): shown only in combat. "Davlenie: +3 (bonus +1)", the buttons -1 / +1 and
"Zadat'..." (a number), all through the command set_morale. The hover names the effect on rolls: the bonus = the scale /
2 (towards 0) on every roll (skills, saves, attacks, maneuvers, CMB, damage, initiative), never AC; the stored scale and
the effects "count morale X higher" are named apart (D-SRC). At the losing / winning edge the line says so. The manual
Sources row of the morale number (the bottom strip, editor mode) stays as it was.
"""
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget
from wp.ui import components as cp

STEP = 1                               # one press moves the scale by one step
STEPS = (("minus", -STEP), ("plus", STEP))


class PressureRow(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.data = block, None
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel()
        lay.addWidget(self.label)
        self.buttons = {}
        for key, delta in STEPS:
            b = QPushButton()
            b.setObjectName("small")
            b.clicked.connect(lambda _=False, d=delta: self.block.run("set_morale", delta=d))
            self.buttons[key] = b
            lay.addWidget(b)
        b = QPushButton()
        b.setObjectName("small")
        b.clicked.connect(self.ask)
        self.buttons["set"] = b
        lay.addWidget(b)
        self.mood = QLabel()
        self.mood.setObjectName("message")
        lay.addWidget(self.mood)
        lay.addStretch(1)

    def tip(self, tr, m):
        lines = [tr("pressure.tip.bonus", bonus="%+d" % m["bonus"], scale="%+d" % m["scale"], d=m["divisor"]),
                 tr("pressure.tip.rolls"),
                 tr("pressure.tip.stored", n="%+d" % m["stored"])]
        if m["effects"]:
            lines.append(tr("pressure.tip.effects", n="%+d" % m["effects"]))
        lines.append(tr("pressure.tip.limits", lo=m["min"], hi=m["max"]))
        return "\n".join(lines)

    def show(self, tr, combat):
        m = (combat or {}).get("morale")
        self.data = m
        self.setVisible(bool(m and m["active"]))
        if not m:
            return
        self.label.setText(tr("pressure.line", scale="%+d" % m["scale"], bonus="%+d" % m["bonus"]))
        tip = self.tip(tr, m)
        self.label.setToolTip(tip)
        self.buttons["minus"].setText(tr("pressure.minus"))
        self.buttons["plus"].setText(tr("pressure.plus"))
        self.buttons["set"].setText(tr("pressure.set"))
        for b in self.buttons.values():
            b.setToolTip(tip)
        cp.grey(self.buttons["minus"], m["stored"] > m["min"], "least")
        cp.grey(self.buttons["plus"], m["stored"] < m["max"], "most")
        self.mood.setText(tr("pressure.mood." + m["mood"]) if m["mood"] else "")
        self.mood.setVisible(bool(m["mood"]))

    def ask(self):
        win, m = self.block.win, self.data or {}
        if win is None:
            return None
        n = win.ask_int(win.tr("pressure.title"), win.tr("pressure.ask", lo=m.get("min", 0), hi=m.get("max", 0)),
                        m.get("stored", 0), lo=m.get("min", 0))
        return None if n is None else self.block.run("set_morale", value=n)
