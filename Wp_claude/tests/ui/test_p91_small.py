"""Package 91, point 6. A small screen with a large scale: 1024 at 125 % and 150 %, 1366 at 150 % (819, 682, 910 points of the
program), and 1366 at 100 % in a combat with a class of a long name. Nothing of the head is cut, every button is inside.
Run: python Wp_claude/tests/ui/test_p91_small.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent / "core", HERE.parent / "model", HERE.parents[1] / "tools", HERE.parents[2]):
    sys.path.insert(0, str(p))

import _p74_kit as kit  # noqa: E402
import ds_look_shots as look  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtCore import QPoint  # noqa: E402
from PySide6.QtWidgets import QLabel  # noqa: E402
from test_p90_play import made  # noqa: E402

S = Suite("test_p91_small")
SMALL = ((819, 614), (682, 512), (910, 512))
KEPT = []


def window():
    if not KEPT:
        _ok, _d, _s, w = made("ragmal", "volshebnik")
        w.set_setting("language", "ru")
        w.show()
        KEPT.append(w)
    return KEPT[0]


def head(w, size, fight):
    """The faults of the head at a size: a cut word, a button outside the visible window."""
    s = w.session
    if fight != s.character.in_combat:
        assert s.dispatch("start_combat" if fight else "end_combat").ok
        w.character_changed()
    w.resize(*size)
    kit.settle()
    h = w.board.header
    out = [x.text() for x in h.findChildren(QLabel) if x.isVisible() and not x.wordWrap() and x.text() and x.width() < x.sizeHint().width()]
    for b in (h.xp.add_button, h.xp.level_button, h.xp.sheet_button):
        if b.isVisible():
            right = b.mapTo(w, QPoint(b.width(), b.height()))
            if b.width() < b.sizeHint().width() or right.x() > w.width() or right.y() > w.height():
                out.append(b.text())
    if not h.xp.sheet_button.isVisible() or not h.xp.add_button.isVisible():
        out.append("no buttons")
    return out


@S.case("head", "819, 682 and 910 points, in and out of a combat: no word of the head is cut, the buttons are in the window", [])
def _():
    w = window()
    return [(z, f, x) for z in SMALL for f in (False, True) for x in head(w, z, f)]


@S.case("page", "the same sizes: no page moves sideways, no cut word, no small target", [])
def _():
    w, out = window(), []
    for z in SMALL:
        w.resize(*z)
        kit.settle()
        out += [(z, k) for k, v in look.problems(w).items() if v] + ([(z, "wide")] if w.board.width() > w.width() else [])
    return out


@S.case("training", "682 points, the tab of the training: the buttons are as wide as their word", [])
def _():
    w = window()
    w.resize(*SMALL[1])
    w.blocks["tabs"].select("training")
    kit.settle()
    out = [(k, v) for k, v in look.problems(w).items() if v]
    w.blocks["tabs"].select("skills")
    return out


@S.case("rows", "two rows only when one has no room: 682 stacked, 1366 one row, and back", (True, False, True))
def _():
    w, out = window(), []
    for z in ((682, 512), (1366, 768), (682, 512)):
        w.resize(*z)
        kit.settle()
        out.append(w.board.header.stacked)
    return tuple(out)


@S.case("long class", "1366 in a combat with a class and a race of long names: nothing is cut", [])
def _():
    w = window()
    who = w.board.header.identity
    w.resize(1366, 768)
    out = head(w, (1366, 768), True)
    who.klass.setText("W" * 30)
    who.race.setText("W" * 20)
    w.adapt()
    kit.settle()
    return out + [x.text() for x in w.board.header.findChildren(QLabel) if x.isVisible() and not x.wordWrap() and x.width() < x.sizeHint().width()]


if __name__ == "__main__":
    code = S.run()
    sys.stdout.flush()
    sys.exit(code)
