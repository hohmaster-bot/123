"""Package 90 (stage 4, a witch played with the mouse): the passion of the pyromancy and the echo of the exomancy raise the
save DC of the spells, the passion also the roll to hit of a spell; the log names a pool and the statuses a cast put on.
Run: python Wp_claude/tests/model/test_p90_passion.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import test_p87b_row as row  # noqa: E402
from test_p87b_brings import take  # noqa: E402

from wp.app import journal_text as jt  # noqa: E402
from wp.app import throw_rows as tw  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import class_view as cv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_p90_passion")


def base():
    return row.hero("koldun")


def pool(ch, pid, n):
    return dispatch(ch, "adjust_value", resource="pool:" + pid, delta=n)


def spell(ch, eid):
    entry = next(e for e in store.load_shipped("spells").entries if e["id"] == eid)
    return row.taken(ch, "spells", store._plain(entry))


@S.case("passion", "the class text: the passion 2 adds 2 to the DC and to the roll to hit of a spell, nothing to another throw",
        (0, 2, 0, 2))
def _():
    ch = take("class_abilities", "koldun_pyro_passion", base())
    hot = pool(ch, "pyro_passion", 2).state
    ray = [tw.of_spell(row.tr, x, spell(x, "ray_of_frost").spells[-1])["to_hit"] for x in (ch, hot)]
    was = cv.spell_dc(base(), 1)
    return cv.spell_dc(ch, 1) - was, cv.spell_dc(hot, 1) - was, len(cv.spell_hit(ch)), ray[1] - ray[0]


@S.case("echo", "every five points of the echo not spent: +1 to the DC, nothing to the roll to hit: 4 / 5 / 14", (0, 1, 2, 0))
def _():
    ch = take("class_abilities", "koldun_exo_echo", base())
    was = cv.spell_dc(ch, 1)
    have = [pool(ch, "exo_echo", n).state for n in (4, 5, 14)]
    return tuple(cv.spell_dc(x, 1) - was for x in have) + (len(cv.spell_hit(have[2])),)


@S.case("log", "the log says the name of the pool and the names of the statuses a cast put on, no id and no empty words",
        (False, True, True))
def _():
    ch = take("class_abilities", "koldun_pyro_passion", base())
    new = pool(ch, "pyro_passion", 1).state
    said = jt.text(new.log[-1], "en", new)
    ch = spell(replace(ch, level=4), "mage_armor")
    cast = dispatch(ch, "cast_spell", spid=ch.spells[-1].spid, circle=1, on_self=(0,)).state
    on = jt.text(cast.log[-1], "en", cast)
    return "pyro_passion" in said, "(" in said, cast.statuses[-1].name in on


@S.case("hunt", "Hunt for incarnations: the button of the statuses was free; one press = 4 mana and +1 (again: +2), too little mana is refused; "
        "a file of 2026.12.25.4 learns it and its two old buttons go", ("hunt", [4, 8], [1, 2], 1, 0))
def _():
    import json
    from types import SimpleNamespace
    from wp.app import status_list
    from wp.storage import entry_fill
    old = json.load(open(entry_fill.PATH, encoding="utf-8"))["changes"]["2026.12.25.5"]["hunt_for_incarnations"]
    ch = dispatch(row.hero("volshebnik"), "catalog_add", kind="race_abilities", entry=old, grants=()).state
    ch = entry_fill.fill(ch, "2026.12.25.4")
    f, a, _h = status_list.press(SimpleNamespace(character=ch), "hunt_for_incarnations")
    spent, stacks, now = [], [], ch
    for _n in range(2):
        now = dispatch(now, "use_active", fid=f.fid, aid=a.aid).state
        spent.append(dv.mana_pool(ch).current - dv.mana_pool(now).current)
        stacks.append(next(max(1, x.stacks) for x in now.statuses if x.sid == "hunt_for_incarnations" and x.active))
    return a.aid, spent, stacks, len(f.actives), len(f.triggers)


@S.case("absorbed", "a hit of 9 with 6 mana that takes damage: the log says mana 6 and HP 3; nothing taken = no word", (True, True, False))
def _():
    ch = replace(base(), hp_current=20, balance_current=20, in_combat=False)
    ch = dispatch(ch, "adjust_value", resource="mana", delta=6 - dv.mana_pool(ch).current).state
    said = [jt.text(x.log[-1], "en", x) for x in (dispatch(c, "take_hit", rows=((9, "fire"),)).state
                                                  for c in (replace(ch, absorbers=("mana",)), ch))]
    return " 6;" in said[0], said[0].count("3") > 0, "absorbed" in said[1]


if __name__ == "__main__":
    sys.exit(S.run())
