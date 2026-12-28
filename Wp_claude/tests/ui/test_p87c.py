"""Package 87A2 C through the window: a spell with a roll to hit is two throws, like an attack: the cast pays and throws the
roll with the lucky one, the damage goes apart; two cells behind it in the wheel; a file of the version before learns it.
Hero: Str 16 (+3), Dex 14 (+2), level 1, 9 mana. Run: python Wp_claude/tests/ui/test_p87c.py"""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.app import radial_ways as rw  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model.character import Ability  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402
from wp.ui import radial_ring  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui import run_action as act  # noqa: E402
from test_p79be import strong  # noqa: E402

S = Suite("test_p87c")
SPELLS = {e["id"]: e for e in store.load_shipped("spells").entries}
HITS = ("ranged_touch", "melee_touch", "ranged", "melee")


def hero(tag, *eids, fight=True):
    s, w = strong(tag)
    ch = replace(s.character, class_id="", level=1, mana=Pool(9, 9), abilities=dict(s.character.abilities, int=Ability(base=14)))
    s.character = replace(ck.pack(ch, "otstupnik_1").state, mana=Pool(9, 9))
    for eid in eids:
        r = s.dispatch("catalog_add", kind="spells", entry=SPELLS[eid])
        assert r.ok, r.message
    w.set_setting("roll_damage_way", "apart")
    if fight:
        assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    w.clipboard.text = ""
    return s, w


def rolls(w):
    out = [x.split(" ")[1] for x in w.clipboard.text.split("\n") if x]
    w.clipboard.text = ""
    return out


def spid(s):
    return s.character.spells[-1].spid


def cell(s):
    return {"kind": qc.SPELL, "id": spid(s), "name": ""}


def mana(s):
    return s.character.mana.current


@S.case("two throws", "Shocking Grasp: the cast pays its mana and throws +3 and the lucky one, then 1d6 apart; one undo each",
        (["1d20cs>20+3", "1d20cs>20"], True, ["1d6"], True))
def _():
    s, w = hero("grasp", "shocking_grasp")
    before = mana(s)
    act.cast(w, s, w.tr, rc._run(w), spid(s))
    first, paid = rolls(w), mana(s) < before
    rc.last_damage(w, rc._run(w))
    damage = rolls(w)
    s.undo()
    s.undo()
    return first, paid, damage, mana(s) == before


@S.case("ranged", "a ray takes the ranged number (Dex +2)", ["1d20cs>20+2", "1d20cs>20"])
def _():
    s, w = hero("ray", "ray_of_frost")
    act.cast(w, s, w.tr, rc._run(w), spid(s))
    return rolls(w)


@S.case("no roll", "Fireball: nothing to hit is thrown; package 91: the wheel has its damage behind it", ([], ("hurt",)))
def _():
    s, w = hero("ball", "fireball")
    act.cast(w, s, w.tr, rc._run(w), spid(s))
    return [x for x in rolls(w) if "1d20" in x], tuple(x.do[0] for x in rw.of(s, w.tr, cell(s)))


@S.case("wheel", "two cells: the roll and the damage; the first casts, the second throws the damage of that cast",
        ((("cast", "+3"), ("hurt", "1d6")), ["1d20cs>20+3", "1d20cs>20"], True, ["1d6"]))
def _():
    s, w = hero("wheel", "shocking_grasp")
    ways, before = rw.of(s, w.tr, cell(s)), mana(s)
    radial_ring.press(w, rc._run(w), ways[0])
    first, paid = rolls(w), mana(s) < before
    radial_ring.press(w, rc._run(w), ways[1])
    return tuple((x.do[0], x.price.split(" ")[0]) for x in ways), first, paid, rolls(w)


@S.case("no damage", "a spell whose damage the program does not know has only the circle of the roll", ("cast",))
def _():
    s, w = hero("frost", "ray_of_frost")
    s.character = replace(s.character, spells=tuple(replace(x, damage=()) for x in s.character.spells))
    return tuple(x.do[0] for x in rw.of(s, w.tr, cell(s)))


@S.case("poor", "not enough mana: the circle says why and the press throws nothing", (True, []))
def _():
    s, w = hero("poor", "shocking_grasp")
    s.character = replace(s.character, mana=Pool(0, 9))
    way = rw.of(s, w.tr, cell(s))[0]
    act.cast(w, s, w.tr, rc._run(w), spid(s))
    return bool(way.why), rolls(w)


@S.case("wheel of attacks", "a cast does not become the repeat in the wheel of the attacks", True)
def _():
    from wp.app import strike_wheel as sw
    s, w = hero("again", "shocking_grasp")
    act.cast(w, s, w.tr, rc._run(w), spid(s))
    return st.last(w.tr, s).kind == "spell" and sw._last_press(s) is None


@S.case("form", "the field is a list in the form of an own spell", ("", "ranged_touch", "melee_touch", "ranged", "melee"))
def _():
    from wp.app import forms
    s, _w = hero("form", "fireball", fight=False)
    return tuple(c[0] if isinstance(c, (tuple, list)) else c for c in forms.choices(s, "hit"))


@S.case("catalog", "the marked spells of the catalog: 57 rays and ranged touches, 35 touches ... only the four known words",
        (92, True, True, True))
def _():
    got = {k: e["hit"] for k, e in SPELLS.items() if e.get("hit")}
    return (len(got), set(got.values()) <= set(HITS), got["scorching_ray"] == "ranged_touch",
            not any(e.get("moves") for e in SPELLS.values()))


@S.case("old file", "a file of 2026.12.24.4: the ray learns its roll, the teleport is no movement; what the player set stays",
        ("ranged_touch", False, "melee"))
def _():
    s, _w = hero("old", "ray_of_frost", "dimension_door", "shocking_grasp", fight=False)
    a, b, c = s.character.spells[-3:]
    old = replace(s.character, spells=(replace(a, hit=""), replace(b, moves=True), replace(c, hit="melee")))
    data = json.loads(cio.dumps(old))
    data["app"] = "2026.12.24.4"
    got = cio.loads(json.dumps(data)).spells
    return got[0].hit, got[1].moves, got[2].hit


if __name__ == "__main__":
    sys.exit(S.run())
