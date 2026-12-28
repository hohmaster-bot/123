"""Package 94: the grid of the new main screen with the fullest heroes (live/p94_heroes.py): a Rejndzher of level 6 with an animal, two
summoned creatures and six statuses, a scout, a wizard with twenty spells; the weapons are always in sight, the strip of the creatures
never covers the menu. Run: python Wp_claude/tests/ui/test_p94_full.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
import test_p94_grid as grid  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import QPoint  # noqa: E402

S = Suite("test_p94_full")
TIGHT = (((1366, 768), 1.0), ((1366, 768), 1.25), ((1024, 768), 1.25))


def add(hero):
    @S.case(hero, "the grid of the fullest heroes in the tight windows", [])
    def _():
        return [(size, scale, f) for size, scale in TIGHT for f in grid.faults(hero, size, scale)]


for h in ("full_ranger", "scout", "wizard20"):
    add(h)


@S.case("weapons", "six statuses, a small window, 125 %: both weapon rows are in sight, the statuses scroll", [True, True])
def _():
    _s, w = nsk.window("full_ranger", (1366, 768), 1.25, fight=True)
    a = w.board.parts["attacks"]
    port = a.area.viewport()
    rows = [d["button"] for d in a.widgets.values() if "button" in d]
    return [b.mapTo(port, QPoint(0, b.height())).y() <= port.height() + 1 for b in rows]


@S.case("menu", "1024 px, 125 %, four cells: every menu is still there, the rest of the creatures under More", (True, True))
def _():
    _s, w = nsk.window("full_ranger", (1024, 768), 1.25, fight=True)
    bar, last = w.menuBar(), w.menuBar().actions()[-1]
    right = bar.actionGeometry(last).right()
    return 0 < right <= w.creatures.corner.x(), w.creatures.strip.more.isVisible()


@S.case("creature", "the page of a creature: no word of the program is cut, at 100 and 125 %", [])
def _():
    from wp.ui import ns_kit as nk
    out, mine = [], grid.words()
    for scale in (1.0, 1.25):
        _s, w = nsk.window("full_ranger", (1366, 768), scale, fight=True)
        w.creatures.next()
        nsk.settle(4)
        page = w.creatures.page
        for tab in [k for k in page.card.buttons if k.startswith("tab:")]:
            page.card.buttons[tab].click()
            nsk.settle(3)
            out += [(scale, b.text()) for b in page.findChildren(nk.Button) if b.isVisibleTo(page) and b.cut() and b.text() in mine]
    return sorted(set(out))


@S.case("one-choice", "a switch with one thing to choose from: one press on, one press off, one undo each; the right button opens the list",
        (True, 1, True, 1, True))
def _():
    s, w = nsk.window("full_ranger", (1366, 768), 1.0, fight=True)
    a = w.blocks["combat"].attacks_block
    for f in [f for f in s.character.feats if f.names_choice]:
        assert s.dispatch("set_ability_choice", fid=f.fid, value=f.choice_options[len(f.fid) % 3]).ok
    def mechs():
        from wp.app import class_row as cr
        return {c.key: c.mech for c in cr.cells(s, w.tr)}
    by = mechs()
    land, foe = by["land"], by["foe"]
    before, n = tuple(s.character.statuses), len(s._undo)
    a.mechs["land"].click()
    s._joined = None
    on, one = tuple(s.character.statuses) != before, len(s._undo) - n
    a.mechs["land"].click()
    s._joined = None
    off, two = tuple(x.sid for x in s.character.statuses) == tuple(x.sid for x in before), len(s._undo) - n - 1
    n = len(s._undo)
    a.mechs["foe"].asked.emit()
    return on, one, off, two, len(foe.options) > 1 and len(s._undo) == n


if __name__ == "__main__":
    sys.exit(S.run())
