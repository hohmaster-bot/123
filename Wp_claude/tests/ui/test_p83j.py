"""Package 83 part F through the window: the outer ring of the wheels. A fighter with a sword "Saw" and the special
attack "Peak" made by the form; the mouse is put by the geometry of the wheel. Run: python Wp_claude/tests/ui/test_p83j.py"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from PySide6.QtCore import QPoint, QPointF, QRect  # noqa: E402

from wp.app import radial as geo  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.ui import radial_window  # noqa: E402

from _p87_kit import Key  # noqa: E402
from test_p83e import actions_current, made, peak  # noqa: E402

S = Suite("test_p83j")
SIZE = (1366, 768)


def fighter(tag, balance=0):
    s, w, _it, dlg, rid = made(tag)
    dlg.fields.balance.setValue(balance)
    dlg.accept()
    kit.settle()
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    w.clipboard.text = ""
    return s, w, rid


def open_wheel(w, mid="attacks"):
    m = radial_window.open_menu(w, mid, at=QPoint(SIZE[0] // 2, SIZE[1] // 2))
    m.area = QRect(0, 0, *SIZE)
    m.resize(*SIZE)
    m.start = QPointF(SIZE[0] / 2, SIZE[1] / 2)
    m.moved = False
    m._turn(0)
    return m


def at(m, far, deg):
    return QPointF(m.centre.x() + far * math.sin(math.radians(deg)), m.centre.y() - far * math.cos(math.radians(deg)))


def index(m, kind, oid):
    return next(i for i, c in enumerate(m.circles[m.page]) if c["kind"] == kind and c["id"] == oid)


def on_cell(m, i, name):
    """The mouse goes through the sector i into the ring onto the cell of this name."""
    a = i * m.ring.step
    m.point(at(m, (m.ring.inner + m.ring.outer) / 2, a))
    m.point(at(m, m.ring.outer + 5, a))
    k = next(k for k in range(len(m.cells_of(i))) if m.way(i, k).name == name)
    x, y = geo.cell_centre(m.ring, m.cells_of(i)[k])
    m.point(QPointF(m.centre.x() + x, m.centre.y() + y))
    return k


def last(s):
    return s.character.log[-1].command if s.character.log else ""


def special(s):
    return "special", peak(s).mid


@S.case("armed", "F2: the attacks: ordinary, aimed, aggressive, then the special attack; the armed things", (
        True, ["Saw", 2]))
def _():
    s, w, rid = fighter("p83j_a")
    k = Key(w)
    names, weapons = [x.name for x in k.m.cells], k.m.arms
    k.m.cancel()
    return names == [i18n.t("attack.ordinary"), i18n.t("way.aimed"), i18n.t("way.aggressive"), "Peak"], [weapons[0].name, len(weapons)]


@S.case("cell", "the key up over a weapon presses it: the special attack, its action", (True, -1, "use_maneuver"))
def _():
    s, w, rid = fighter("p83j_b")
    before = actions_current(s.character)
    k = Key(w)
    k.go(*k.place(special(s), "Saw"))
    title = k.m.detail()[0]
    k.m.release()
    kit.settle()
    return "Peak (" in w.clipboard.text and title == "Peak: Saw", actions_current(s.character) - before, last(s)


@S.case("grey", "no balance for it: the weapon is grey, the key up does nothing and says why", (True, "", True))
def _():
    s, w, rid = fighter("p83j_d", balance=99)
    log = len(s.character.log)
    k = Key(w)
    k.go(*k.place(special(s), "Saw"))
    weapon = k.m.chosen()[0]
    k.m.release()
    kit.settle()
    return bool(weapon.why), w.clipboard.text, len(s.character.log) == log


@S.case("aimed", "the aimed attack: one less to hit", True)
def _():
    s, w, rid = fighter("p83j_e")
    k = Key(w)
    k.go(*k.place(("aimed",), "Saw"))
    k.m.release()
    kit.settle()
    return "1d20cs>20+2 " in w.clipboard.text and i18n.t("way.aimed") in w.clipboard.text


@S.case("menu", "the right button on a weapon: the star, out of the wheel, the copy, the free attack", (True, True, True, True))
def _():
    s, w, rid = fighter("p83j_f")
    k = Key(w)
    k.go(*k.place(special(s), "Saw"))
    acts = k.m.context(*k.m.chosen()[:2])
    return tuple(x in acts for x in ("star", "out", "copy", "free"))


@S.case("maneuvers", "F4 is never empty: the ten; the cell of the sword presses the maneuver with it", (
        True, True, "use_standard", False))
def _():
    s, w, rid = fighter("p83j_g")
    empty = factory.new_character()
    s.new("Empty", empty)
    w.character_changed()
    kit.settle()
    has = rm.has_items(s, rm.menu(s, "maneuvers"))
    s2, w2, rid2 = fighter("p83j_g2")
    m = open_wheel(w2, "maneuvers")
    i = index(m, "standard", "trip")
    peak_inner = any(c["id"] == peak(s2).mid for c in m.circles[m.page])
    on_cell(m, i, "Saw")
    m.release()
    kit.settle()
    return has, "(Saw)" in w2.clipboard.text, last(s2), peak_inner


@S.case("own", "a wheel of the player's own with an attack has the same ring; other cells have none", (True, 0))
def _():
    s, w, rid = fighter("p83j_h")
    own = [{"kind": "attack", "id": rid, "name": "Saw"}, {"kind": "command", "id": "heal", "name": ""}]
    m = open_wheel(w, "actions")
    m.circles = (tuple(own),)
    m._turn(0)
    found = bool(m.ways_of[0]), len(m.ways_of[1])
    m.cancel()
    return found


if __name__ == "__main__":
    sys.exit(S.run())
