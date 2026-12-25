"""The fighter of the wheel suites of package 87A: up to four armed things (two blades, a tail, the fist), n techniques, an
add-on like the one of a scout; a held key and a mouse that is put by the geometry of the wheel."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

import _p74_kit as kit  # noqa: E402

from PySide6.QtCore import QCoreApplication, QEvent, QPoint, QPointF, Qt  # noqa: E402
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


LAST = []                              # the window of the case before: it goes, or each case is slower than the last


def fighter(tag, techniques=0, second=True, tail=True, boost=False, fight=True):
    while LAST:
        old = LAST.pop()
        old.close()
        old.deleteLater()
        QCoreApplication.sendPostedEvents(old, QEvent.DeferredDelete)
    s, w = strong(tag)
    LAST.append(w)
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

    def arm(self, name):
        """The wheel turned to this thing, by the turns of the mouse wheel."""
        for _n in range(len(self.m.arms)):
            if self.m.arm.name.startswith(name):
                return self.m.arm
            self.m.next_arm()
        raise KeyError(name)

    def cell(self, key):
        """The number of this attack on its page, the wheel turned to the page."""
        for _n in range(len(self.m.pages)):
            got = next((i for i, c in enumerate(self.m.cells) if c.key == key), None)
            if got is not None:
                return got
            self.m.turn()
        raise KeyError(key)

    def place(self, key, name="", part=sw.BOTH, boost=None):
        """(x, y) of a part of this attack with this thing; boost = the number of a boost: its ring, the cell lit first."""
        m = self.m
        if name:
            self.arm(name)
        i, d = self.cell(key), self.m.disc
        if boost is not None:
            self.go(*sw.polar((d.inner + d.big) / 2, i * d.step))
            k = sw.ring_parts(m.cells[i]).index((boost, part))
            return sw.polar((d.ring + d.reach) / 2, sum(sw.ring_spans(d, i, m.cells[i])[k]) / 2)
        if part == sw.BOTH:
            return sw.polar((d.inner + d.big) / 2, i * d.step)
        return sw.polar((d.big + d.halves) / 2, sum(sw.half_spans(d, i, m.cells[i])[part]) / 2)

    def middle(self, part=sw.BOTH):
        r = self.m.disc.mid
        return {sw.BOTH: (0, r * 0.4), sw.HIT: (-r * 0.35, -r * 0.6), sw.HURT: (r * 0.35, -r * 0.6)}[part]
