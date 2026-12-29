"""Package 94, the grid of the new main screen, measured in the built window: 1366x768, 1024x768, 1920x1080 at 100 and 125 %: at most 4
left edges and 4 widths of buttons in a block, nothing lies over anything, no scroll bar of the window, no text under 12 px, no word
of the program cut (names of things from the data may be cut in the middle). Run: python Wp_claude/tests/ui/test_p94_grid.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

import wp.i18n  # noqa: E402

S = Suite("test_p94_grid")
HEROES = ("rn_warrior", "rn_ranger", "clementine", "empty")
FREE = ("tabs", "tabs2")                       # the tabs are the tables of package 95; only their new box is measured
OWN = {"attacks": 5}                   # a weapon row: name, arrow, hit, damage, small buttons


def words():
    with open(os.path.join(os.path.dirname(wp.i18n.__file__), "ru.json"), encoding="utf-8") as f:
        d = json.load(f)
    return {v for v in d.values() if isinstance(v, str)}


def faults(hero, size, scale):
    _s, w = nsk.window(hero, size, scale, fight=True)
    out = []
    if not w.board.done["fits"]:
        out.append("does not fit")
    out += ["over: %s %s" % p for p in nsk.blocks_apart(w)]
    if w.scroll.verticalScrollBar().maximum() or w.scroll.horizontalScrollBar().maximum():
        out.append("the window scrolls")
    for bid, d in nsk.grid(w).items():
        most = OWN.get(bid, nsk.MOST)
        if bid not in FREE:
            out += ["%s %s %s" % (bid, k, d[k]) for k in ("lefts", "widths") if len(d[k]) > most]
        out += ["%s %s %s" % (bid, k, d[k]) for k in ("over", "small", "outside", "bars") if d[k]]
    mine = words()
    out += ["cut: %s %s" % (b, t) for b, t in nsk.cut(w) if t in mine or t.split(":")[0] in mine]
    return out


def add(hero):
    @S.case(hero, "the grid, six windows", [])
    def _():
        return [(size, scale, f) for size in nsk.SIZES for scale in nsk.SCALES for f in faults(hero, size, scale)]


for h in HEROES:
    add(h)


@S.case("still", "a number changes: nothing moves (rule 7)", True)
def _():
    s, w = nsk.window("rn_warrior", fight=True)

    def places():
        return dict(w.board.done["rects"]), [(b.mapTo(w, b.rect().topLeft()).x(), b.width()) for b in w.blocks["combat"].main_buttons.values()]
    was = places()
    for command, params in (("change_resource", dict(resource="spirit", delta=-3)), ("set_morale", dict(delta=-4)), ("take_damage", dict(amount=5))):
        s.dispatch(command, **params)
    nsk.settle(4)
    return places() == was


@S.case("empty", "an empty hero sees no empty rows: no mana, no class rows, no abilities", (True, False, False, 0))
def _():
    _s, w = nsk.window("empty", fight=True)
    r, a = w.blocks["resources"], w.blocks["combat"].attacks_block
    return "hp" in r.lines, "mana" in r.lines, "abilities" in a.tabs and a.tabs["abilities"].isVisibleTo(w), len(a.mechs)


if __name__ == "__main__":
    sys.exit(S.run())
