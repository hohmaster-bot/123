"""Package 93 3.2: every place that shows the dice of a weapon shows the ones of THIS hero, the usual ones beside them when they
differ (RULES/combat.md "The size in the dice": 1d12 of a large hero = 3d6). Run: python Wp_claude/tests/app/test_p93_dice.py"""
import os
import sys
import tempfile
from dataclasses import replace
from itertools import count

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(HERE, "..", "core"), ROOT]
from _runner import Suite  # noqa: E402

from wp.app import catalog_columns as cc  # noqa: E402
from wp.app import creation_things, dice_shown, ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model import body_view  # noqa: E402
from wp.model import special as spc  # noqa: E402

S = Suite("test_p93_dice")
NUMBER = count()
TMP = tempfile.mkdtemp(prefix="wp_p93d_")
USUAL = "\u043e\u0431\u044b\u0447\u043d\u043e"


def TR(key, **kw):
    return i18n.t(key, "ru", **kw)


def session(size):
    place = os.path.join(TMP, str(next(NUMBER)))
    s = Session(os.path.join(place, "characters"), os.path.join(place, "settings"))
    if size != "none":
        s.new("Hero")
        s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", "godbound"))
        s.character = replace(s.character, size=size)
    return s


def column(s, eid):
    row = next(r for r in ui_data.catalog_index(s, kind="weapons")["rows"] if r.id == eid)
    return cc.cell(cc.Context(s, TR), row, "damage").text


@S.case("catalog", "gb_great_axe (small 1d10, medium 1d12) in the list: small 1d10, medium 1d12 alone, large 3d6; no hero: the medium dice",
        ("1d10 (%s 1d12)" % USUAL, "1d12", "3d6 (%s 1d12)" % USUAL, "1d12"))
def _():
    out = [column(session(z), "gb_great_axe") for z in ("small", "medium", "large")]
    e = ui_data.catalog_entry(session("medium"), "weapons", "gb_great_axe")
    return tuple(out + [dice_shown.text(TR, None, e)])


@S.case("shop", "the shop of the creation and the hover of a thing say the same as the list", (True, True))
def _():
    from wp.ui import gear_logic
    s = session("large")
    e = ui_data.catalog_entry(s, "weapons", "gb_great_axe")
    want = dice_shown.text(TR, s.character, e)
    s.dispatch("catalog_add", kind="weapons", entry=e)
    it = s.character.items[-1]
    lines = [t for t, _c in gear_logic.hover_lines(it, s.view("items")["gear"], TR, "", ch=s.character)]
    return want in creation_things.numbers(TR, s, "weapons", e), any(want in x for x in lines)


@S.case("same", "for every weapon of the catalog and every size the shown dice are the dice of the throw", [])
def _():
    wrong = []
    for size in ("small", "medium", "large", "huge"):
        s = session(size)
        for e, _layer in cs.merged(s.catalog("weapons")):
            if not e.get("damage_medium"):
                continue
            die, steps = body_view.die_steps(s.character, e.get("damage_small", ""), e["damage_medium"])
            if dice_shown.shown(s.character, e.get("damage_small", ""), e["damage_medium"])[0] != spc.step_die(die, steps, s.character):
                wrong.append((size, e["id"]))
    return wrong


if __name__ == "__main__":
    sys.exit(S.run())
