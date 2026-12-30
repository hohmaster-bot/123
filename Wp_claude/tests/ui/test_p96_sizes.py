"""Package 96.3 and L3: two panels of tabs side by side from width / scale 1738, never the same tab in both; one panel at 1366, at 1024 the
column of buttons with a panel over the middle; "auto" on 1920x1009 is 1.4 and one panel; the grid at 1536x800 and 1920x1009 with "auto". By
hand: 1920 - 256 - 618 - 2 x 8 (outer) - 2 x 8 (columns) = 1014, two panels of (1014 - 8) / 2 = 503. ASCII only.
Run: python Wp_claude/tests/ui/test_p96_sizes.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.ui import auto_scale as asc  # noqa: E402
from wp.ui.ns_second import PART, SECOND  # noqa: E402

S = Suite("test_p96_sizes")
KEPT = []


def window(size=(1920, 1080), scale=1.0, hero="rn_ranger"):
    if not KEPT:
        KEPT.append(nsk.window(hero, size, scale, fight=True))
    s, w = KEPT[0]
    if scale is None:
        s.settings("settings_reset", key="ui_scale")
    else:
        s.settings("settings_set", key="ui_scale", value=scale)
    w.expand_block(None)
    w.resize(*size)
    nsk.settle(3)
    w.rescale(first=True)
    w.refit()
    nsk.settle(3)
    return s, w


def two(w):
    return PART in w.board.done["rects"]


@S.case("two", "1920 at 100 %: two panels of 503 px side by side, other tabs in them; at 110 % (1745) still two; at 1366 one; at 1737 one, at 1738 two",
        (True, [503, 503], True, True, False, (False, True)))
def _():
    _s, w = window()
    r = w.board.done["rects"]
    first = two(w), [r["tabs"][2], r[PART][2]], w.blocks["tabs"].tab != w.blocks[SECOND].tab
    window(scale=1.1)
    more = two(w)
    window((1366, 768))
    small = two(w)
    edge = tuple(two(window((n, 900))[1]) for n in (1737, 1738))
    return first + (more, small, edge)


@S.case("never-twice", "a tab open in the other panel comes to the one that asks, the other takes the tab that stood here; each keeps its own afterwards",
        (("class", "skills"), ("skills", "class"), ("summons", "class")))
def _():
    _s, w = window()
    a, b = w.blocks["tabs"], w.blocks[SECOND]
    a.select("skills")
    b.select("class")
    out = []
    a.select("class")
    out.append((a.tab, b.tab))
    b.select("class")
    out.append((a.tab, b.tab))
    a.select("summons")
    out.append((a.tab, b.tab))
    return tuple(out)


@S.case("kept", "the tab of the second panel is remembered with the hero", "injuries")
def _():
    s, w = window()
    w.blocks[SECOND].select("injuries")
    return s.character.char_settings.get("screen_second_tab")


@S.case("whole", "'Unfold' of a page of the second panel takes the whole window and folds back into its place", (True, True))
def _():
    _s, w = window()
    w.blocks[SECOND].select("skills")
    w.expand_block(SECOND)
    nsk.settle(3)
    big = w.board.done["rects"].get(PART, (0, 0, 0, 0))[2] > 1800
    w.expand_block(None)
    nsk.settle(3)
    return big, two(w)


@S.case("narrow", "1024: one column of buttons 94 px, the panel over the middle opens and closes; no second one", (94, False, True, False))
def _():
    _s, w = window((1024, 768))
    t = w.blocks["tabs"]
    if not t.shut:
        t.close_panel()
    wide = w.board.done["rects"]["tabs"][2]
    t.open_group("skills")
    nsk.settle(2)
    on = t.panel.isVisible()
    t.open_group("skills")
    nsk.settle(2)
    return wide, two(w), on, t.panel.isVisible()


@S.case("auto", "'auto': 1536x800 is 1.0 and 1920x1009 is 1.15 (package 101, B5), one panel each", ((1.0, False), (1.15, False)))
def _():
    out = []
    for size in ((1536, 800), (1920, 1009)):
        s, w = window(size, None)
        out.append((asc.number(s), two(w)))
    return tuple(out)


@S.case("grid", "L4: the script of the grid at 1536x800 and 1920x1009 with 'auto' and at 1920x1080 with two panels: no overlap, no scroll bar of the window, no "
        "text under 12 px, no button outside its block", [])
def _():
    out = []
    for size, scale in (((1536, 800), None), ((1920, 1009), None), ((1920, 1080), 1.0)):
        _s, w = window(size, scale)
        out += [(size, "over") + p for p in nsk.blocks_apart(w)]
        if w.scroll.verticalScrollBar().maximum() or w.scroll.horizontalScrollBar().maximum():
            out.append((size, "scrolls"))
        for bid, d in nsk.grid(w).items():
            out += [(size, bid, k, d[k]) for k in ("over", "small", "outside", "bars") if d[k]]
    return out


if __name__ == "__main__":
    sys.exit(S.run())
