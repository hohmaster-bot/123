"""Package 100 (queue task 80, A): the second look at the styles: air round the words, the signs of the drawings, good and bad statuses.
ASCII only. Run: python Wp_claude/tests/ui/test_p100_look.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402
from PySide6.QtGui import QFontMetrics  # noqa: E402

from wp.app import status_list as sl  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402
from wp.ui import ns_look as lk  # noqa: E402
from wp.ui import skins  # noqa: E402

S = Suite("test_p100_look")
AIR = 5                                # px at each side: the text of the task
STYLES = ("dark", "gold", "neon", "parchment")
KEPT = {}


def window(style):
    if not KEPT:
        KEPT["s"], KEPT["w"] = nsk.window("full_ranger", fight=True)
        for eid in ("spellhand_bless", "sickened"):
            from wp.app import ui_data
            if not any(x.source == "catalog:" + eid for x in KEPT["s"].character.statuses):
                assert KEPT["s"].dispatch("catalog_add", **ui_data.take_params(KEPT["s"], "statuses", eid)).ok
            assert KEPT["s"].dispatch("activate_status", sid=next(x.sid for x in KEPT["s"].character.statuses if x.source == "catalog:" + eid), ticks=5).ok
    w = KEPT["w"]
    w.choose_theme(style)
    w.character_changed()
    nsk.settle(3)
    return KEPT["s"], w


@S.case("air", "a word stands 5 px from the arrow and from the edge of its button, in every style", [])
def _():
    out = []
    for style in STYLES:
        _s, w = window(style)
        for bid in ("statuses", "combat", "attacks", "header"):
            block = w.board.header if bid == "header" else w.board.parts.get(bid)
            for b in nsk.shown(block, nk.Button) if block is not None else ():
                if b.property("ns") == "b" and b.text() and not b.left() and (b.sign or bid == "header"):
                    part = lk.size(lk.SIGN_PART) if b.sign else 0
                    free = b.width() - part - QFontMetrics(b.face()).horizontalAdvance(b.shown_text())
                    if free < 2 * AIR or b.cut():
                        out.append((style, bid, ascii(b.text()), free))
    return out


@S.case("cells", "the words of the saves and the parameters keep off the edge of their cells", [])
def _():
    out = []
    for style in STYLES:
        _s, w = window(style)
        for nid, c in w.blocks["parameters"].ns.items():
            free = c.word.width() - QFontMetrics(c.word.face()).horizontalAdvance(nk.QLabel.text(c.word))
            if free < 2 * AIR or c.word.cut():
                out.append((style, nid, free))
    return out


@S.case("tones", "Bless is good, sickened bad on the hero; the buttons know it", ({"good"}, {"bad"}, True))
def _():
    s, w = window("dark")
    items = {i.data.source: i for i in sl.items(s) if i.what == sl.STATUS}
    good, bad = items["catalog:spellhand_bless"], items["catalog:sickened"]
    cells = w.blocks["statuses"].cells
    return {good.tone}, {bad.tone}, all(cells[i.key].mood == i.tone for i in (good, bad) if i.key in cells) and bad.key in cells


def color(b, x):
    c = b.grab().toImage().pixelColor(x, b.height() // 2 - 6)
    return "good" if c.green() > c.red() else "bad"


@S.case("plate", "a skin: a green or a red plate without the arrow of a list; a plain style: a coloured edge and the arrow stays",
        {t: (["good", "bad"], t != "dark") for t in STYLES})
def _():
    out = {}
    for style in STYLES:
        window(style)
        made = []
        for mood in ("good", "bad"):
            b = nk.Button("Name", "b", look=lk.OPEN)
            b.mood = mood
            b.setFixedSize(144, 26)
            made.append((color(b, 2 if style == "dark" else 100), b.plated()))
        out[style] = [m for m, _p in made], all(p for _m, p in made)
    return out


@S.case("signs", "every skin draws the signs of the drawings; a calm style none", [False, True, True, True])
def _():
    out = []
    for style in STYLES:
        _s, w = window(style)
        places = w.menu_signs.places()
        words = len([a for a in w.menuBar().actions() if a.isVisible()])
        before = w.menu_signs.grab().toImage()
        x, y = places[0]
        out.append(len(places) == words - 1 and skins.now() is not None and before.pixelColor(x, y) != before.pixelColor(x, 1))
    return out


@S.case("sheet", "the button of the sheet has its word alone", ("", True))
def _():
    _s, w = window("gold")
    b = w.board.header.xp.sheet
    return b.sign, not b.cut()


if __name__ == "__main__":
    sys.exit(S.run())
