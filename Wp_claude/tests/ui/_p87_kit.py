"""The fighter of the wheel suites of package 87A: up to four armed things (two blades, a tail, the fist), n techniques, an
add-on like the one of a scout; a held key and a mouse that is put by the geometry of the wheel."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

import _p74_kit as kit  # noqa: E402

from PySide6.QtCore import QEvent, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402

from wp.app import strike_wheel as sw  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.core.natural import NaturalAttack  # noqa: E402
from wp.model.character import Feat, Maneuver, Special  # noqa: E402
from wp.ui import lite_mode, radial_window  # noqa: E402

from test_p79be import strong, weapon  # noqa: E402

NAMES = ("Peak", "Whirlwind of blades", "Low sweep", "Feint", "Crushing blow", "Shield bash", "Long thrust", "Riposte", "Cleave",
         "Pommel strike", "Blood oath", "Last stand")
CENTRE = QPoint(683, 384)
KEY = 7


def fighter(tag, techniques=0, second=True, tail=True, boost=False, fight=True):
    s, w = strong(tag)
    one = weapon(s, w, "Saw", damage_medium="2d6")
    two = weapon(s, w, "Knife", damage_medium="1d4") if second else None
    w.set_setting("roll_damage_way", "apart")
    ch = s.character
    ms = tuple(Maneuver("t%d" % i, NAMES[i], special=Special(with_what="any")) for i in range(techniques))
    feats = ch.feats + (Feat("bal", "Poise", effects=(Effect("balance_max", 10),)),)
    if tail:
        feats += (Feat("tail", "Tail", natural_attacks=(NaturalAttack("Tail", dice="1d8"),)),)
    st = (Status("Scout", sid="scout", active=False, strike={"dice": "1d8", "condition": "moved_ge:2"}),) if boost else ()
    s.character = replace(ch, maneuvers=ms, feats=feats, statuses=ch.statuses + st)
    if fight:
        assert s.dispatch("start_combat").ok
    w.clipboard.text = ""
    w.character_changed()
    kit.settle()
    return s, w, one, two


class Key:
    """The held key of the menu through the real Holder, and the mouse."""

    def __init__(self, w, at=CENTRE, mid="attacks"):
        self.w, self.down = w, True
        self.holder = lite_mode.of(w).holder
        self.holder.press(KEY, None, lambda: radial_window.open_menu(w, mid, at=at), down=lambda: self.down)
        self.m = w.radial

    def event(self, kind, x, y, button=Qt.LeftButton):
        pos = QPointF(self.m.centre.x() + x, self.m.centre.y() + y)
        down = button if kind == QEvent.MouseButtonPress else Qt.NoButton
        return QMouseEvent(kind, pos, self.m.mapToGlobal(pos.toPoint()).toPointF(), button, down, Qt.NoModifier)

    def go(self, x, y):
        self.m.mouseMoveEvent(self.event(QEvent.MouseMove, x, y, Qt.NoButton))

    def click(self, x, y, button=Qt.LeftButton):
        self.go(x, y)
        self.m.mousePressEvent(self.event(QEvent.MouseButtonPress, x, y, button))
        self.m.mouseReleaseEvent(self.event(QEvent.MouseButtonRelease, x, y, button))
        kit.settle()

    def up(self):
        self.down = False
        self.holder.tick()
        kit.settle()

    def kind(self, key):
        """The mouse on this kind."""
        m = self.m
        i = next(i for i, k in enumerate(m.kinds) if k.key == key)
        self.go(*sw.polar((m.disc.mid + m.disc.kinds) / 2, i * m.disc.step))
        return i

    def place(self, key, name, part=""):
        """(x, y) of a weapon (its name line) or of one of its circles, the kind lit first."""
        m, i = self.m, self.kind(key)
        ws = m.kinds[i].weapons
        k = next(k for k, w in enumerate(ws) if w.name.startswith(name))
        span = sw.row(m.disc, i, len(ws))[k]
        if part:
            return sw.circles(m.disc, span, ws[k])[part]
        x, y, wide, _high = sw.box(m.disc, span)
        return x + wide / 2, y + sw.NAME_H * m.disc.scale / 2

    def middle(self, part):
        return sw.middle(self.m.disc, self.m.again[1])[part]
