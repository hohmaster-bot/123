"""Queue task 40, points 3, 4, 5, 9 (owner 28 Dec 2026): the size as steps, the dice of the small, the enhancement of natural armor; heroes of
three sizes, a companion and a summoned creature. Numbers by hand from RULES/combat.md "Size and speed", "The size and the dice".
Run: python Wp_claude/tests/model/test_p96r_size.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import size_view as sv  # noqa: E402
from wp.model import stats_view as stv  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p96r_size")
E = ef.Effect
STATUS = {
    "enlarge": (E("stat:str", 2, "size"), E("stat:dex", -2, "size"), E("size_step", 1)),
    "reduce": (E("stat:dex", 2, "size"), E("stat:str", -2, "size"), E("size_step", -1)),
    "two": (E("size_step", 2),), "category": (E("size_category", 1),), "becomes": (E("size", 1, note="large"),),
    "bow": (E("weapon_die_step", 1, scope="ranged"),), "blades": (E("weapon_die_step", 1, scope="melee"),),
    "jaw": (E("weapon_die_step", 2, scope="natural"),), "hollow": (E("weapon_die_step", -1, scope="melee_natural"),),
    "bark": (E("natural_armor_enhancement", "min(5,2+max(0,level-3)/3)", "enhancement"),),
    "bear": (E("natural_armor_enhancement", 2, "enhancement"),), "hide": (E("ac", 2, "natural"),),
    "growth": (E("natural_armor_bonus", 2, "natural"),), "legend": (E("natural_armor_bonus", 6, "natural"),),
    "sr12": (E("spell_resistance", 12),), "sr15": (E("spell_resistance", 15),), "sr_more": (E("spell_resistance", 3, stacks=True),),
}


def on(ch, *names):
    for n in names:
        ch = dispatch(ch, "add_status", status=ef.Status(n, sid=n, effects=STATUS[n], active=False), active=True).state
    return ch


def hero(size="medium", *names):
    """Str 10, Dex 10, BAB 0."""
    return on(replace(Character(), size=size, level=5), *names)


def numbers(ch):
    """(hit, AC, CMB, CMD, size)."""
    return dv.size_mod(ch), dv.ac(ch), stv.cmb(ch).total, stv.cmd(ch).total, sv.size(ch)


@S.case("enlarge", "Str 12, Dex 8: hit -1; AC 10 - 1 - 1 = 8; CMB +1 (Str) +1 = 2; CMD 10 + 1 - 1 + 1 = 11; a small one gets medium: 0, 9, 1, 10; "
        "a large one gets huge: -2, 10 - 1 - 2 = 7, 1 + 2 = 3, 10 + 0 + 2 = 12",
        ((-1, 8, 2, 11, "large"), (0, 9, 1, 10, "medium"), (-2, 7, 3, 12, "huge")))
def _():
    return tuple(numbers(hero(s, "enlarge")) for s in ("medium", "small", "large"))


@S.case("reduce", "Str 8, Dex 12: hit +1; AC 10 + 1 + 1 = 12; CMB -1 - 1 = -2; CMD 10 + 0 - 1 = 9; a small one gets tiny: 2, 13, -3, 8; a large one "
        "gets medium: 0, 11, -1, 10", ((1, 12, -2, 9, "small"), (2, 13, -3, 8, "tiny"), (0, 11, -1, 10, "medium")))
def _():
    return tuple(numbers(hero(s, "reduce")) for s in ("medium", "small", "large"))


@S.case("largest", "two enlargements: the larger one (2 and 1 -> huge); up 1 and down 1 = as before; up 2 and down 1 = large; becomes large: a small, "
        "a medium, a large one", ("huge", "large", "medium", "large", ("large", "large", "large")))
def _():
    return (sv.size(hero("medium", "two", "enlarge")), sv.size(hero("medium", "enlarge", "category")), sv.size(hero("medium", "enlarge", "reduce")),
            sv.size(hero("medium", "two", "reduce")), tuple(sv.size(hero(s, "becomes")) for s in ("small", "medium", "large")))


@S.case("template", "Large by a template is the own size: a large race with it is large, once; enlarged it is huge; a medium one large", ("large", "huge", "large"))
def _():
    from wp.model.template import Template
    big = lambda ch: replace(ch, templates=(Template(tid="big", name="Big", effects=STATUS["becomes"]),))      # noqa: E731
    return sv.size(big(hero("large"))), sv.size(on(big(hero("large")), "enlarge")), sv.size(big(hero()))


@S.case("back", "taken off, every number is as before", True)
def _():
    before = hero()
    ch = on(before, "enlarge", "bark")
    for n in ("enlarge", "bark"):
        ch = dispatch(ch, "remove_status", sid=n).state
    return numbers(ch) == numbers(before) and dv.ac(ch, "parry") == dv.ac(before, "parry")


@S.case("bow", "[the task] a medium hero, longbow 1d6 / 1d8: Reduce 1d6; Reduce + Gravity Bow 1d8; Enlarge + Gravity Bow 2d6; Gravity Bow alone 2d6; "
        "a large hero with it: huge, 3d6", ("1d8", "1d6", "1d8", "2d6", "2d6", "3d6"))
def _():
    bow = lambda ch: sv.die(ch, "1d6", "1d8", "ranged")      # noqa: E731
    return (bow(hero()), bow(hero("medium", "reduce")), bow(hero("medium", "reduce", "bow")), bow(hero("medium", "enlarge", "bow")),
            bow(hero("medium", "bow")), bow(hero("large", "bow")))


@S.case("which", "the step of the die only for its attacks: Gravity Bow not for a sword, thrown or a claw; Lead Blades for melee; Strong Jaw (2) for a "
        "claw 1d6: 1d8, then 2d6; Hollow Blades: a sword 1d8 -> 1d6, a claw 1d6 -> 1d4, a bow stays",
        (("1d8", "1d8", "1d8"), ("2d6", "1d8"), ("2d6", "1d8"), ("1d6", "1d4", "1d8")))
def _():
    die = lambda ch, kind, d="1d8": sv.die(ch, d, d, kind)      # noqa: E731
    a, b, c, d = (hero("medium", n) for n in ("bow", "blades", "jaw", "hollow"))
    return ((die(a, "melee"), die(a, "thrown"), die(a, "natural")), (die(b, "melee"), die(b, "natural")),
            (die(c, "natural", "1d6"), die(c, "melee")), (die(d, "melee"), die(d, "natural", "1d6"), die(d, "ranged")))


@S.case("small", "[the fault] an attack of the body 1d8 of a small hero enlarged: one step, 1d10 (was 2d6); of a medium one 2d6; 1d6 of a medium one: one "
        "step, 1d8; 1d3 -> 1d4; reduced: 1d8 -> 1d6", ("1d10", "2d6", "1d8", "1d4", "1d6"))
def _():
    die = lambda size, d, st="enlarge": sv.die(hero(size, st), d, d, "natural")      # noqa: E731
    return die("small", "1d8"), die("medium", "1d8"), die("medium", "1d6"), die("medium", "1d3"), die("medium", "1d8", "reduce")


@S.case("columns", "a weapon 1d6 / 1d8: small, medium, large hero without anything; a small one enlarged takes the medium die", ("1d6", "1d8", "2d6", "1d8"))
def _():
    return tuple(sv.die(hero(s), "1d6", "1d8", "melee") for s in ("small", "medium", "large")) + (sv.die(hero("small", "enlarge"), "1d6", "1d8", "melee"),)


@S.case("natural", "Barkskin at level 5: 2 + 2 / 3 = 2 on top of the own natural armor 2: AC 14; with the bear (2) no more; level 12: 5 -> 17; level 20: 17; "
        "touch AC has none of it: 10; without own natural armor 12", (14, 14, 17, 17, 10, 12))
def _():
    ch = hero("medium", "hide", "bark")
    at = lambda n: dv.ac(replace(ch, level=n))                  # noqa: E731
    return dv.ac(ch), dv.ac(on(ch, "bear")), at(12), at(20), dv.ac(ch, "touch"), dv.ac(hero("medium", "bark"))


@S.case("natural-spell", "[Q710] own natural armor 2 and Animal Growth 2: AC 14 (was 12); with Legendary Proportions the larger: 10 + 2 + 6 = 18; with "
        "Barkskin (2 at level 5) 20; touch 10; without own natural armor 12", (14, 18, 20, 10, 12))
def _():
    both = hero("medium", "hide", "growth", "legend")
    return (dv.ac(hero("medium", "hide", "growth")), dv.ac(both), dv.ac(on(both, "bark")), dv.ac(both, "touch"), dv.ac(hero("medium", "growth")))


@S.case("natural-data", "[Q710] the three spells of the catalog give it this way", (2, 6, 6))
def _():
    import json
    from _runner import ROOT
    with open(os.path.join(ROOT, "wp", "catalog", "data", "statuses", "spells_hand.json"), encoding="utf-8") as f:
        got = {e["id"]: {x["target"]: x["value"] for x in e.get("effects", ())} for e in json.load(f)["entries"]}
    return tuple(got["spellhand_" + n].get("natural_armor_bonus") for n in ("animal_growth", "legendary_proportions", "frightful_aspect"))


@S.case("sr", "[Q709] spell resistance 12 and 15: 15, not 27; one that is marked as stacking (3) is added: 18", (15, 18))
def _():
    from wp.model import defense_view as dfv
    ch = hero("medium", "sr12", "sr15")
    return dfv.spell_resistance(ch), dfv.spell_resistance(on(ch, "sr_more"))


CARD = {"name": "Wolf", "tier": "simple", "hp_max": "13", "ac": "14", "cmb": "2", "cmd": "14",
        "attacks": [{"name": "Bite", "bonus": "2", "damage": "1d6+1"}, {"name": "Slam", "bonus": "2", "damage": "1d8"}]}


def beast(size, *names, **more):
    ch = dispatch(hero(), "create_creature", fields=dict(CARD, size=size, **more)).state
    for n in names:
        ch = dispatch(ch, "creature_add_status", cid="cr1", status=ef.Status(n, sid=n, effects=STATUS[n], active=False)).state
    return ch


def card(ch):
    n = sm.numbers(ch, ch.creatures[0])
    return n["ac_cells"]["2"], n["attacks"][0]["bonus"], n["cmb"], n["cmd"], tuple(a["damage"] for a in n["attacks"])


@S.case("creature", "a medium beast enlarged: AC 13, hit +1, CMB 3, CMD 15, 1d6+1 -> 1d8+1, 1d8 -> 2d6; a small one: AC 13, +1, 3, 15 (one size is one "
        "point), 1d8+1 and 1d10; a large one gets huge: the same differences, 1d8+1 and 2d6",
        ((13, 1, 3, 15, ("1d8+1", "2d6")), (13, 1, 3, 15, ("1d8+1", "1d10")), (13, 1, 3, 15, ("1d8+1", "2d6"))))
def _():
    return tuple(card(beast(s, "enlarge")) for s in ("medium", "small", "large"))


@S.case("creature reduced", "AC 15, hit +3, CMB 1, CMD 13, 1d6+1 -> 1d4+1, 1d8 -> 1d6; taken off: the card as it was; Barkskin +2 and the bear +2: AC 16",
        ((15, 3, 1, 13, ("1d4+1", "1d6")), (14, 2, 2, 14, ("1d6+1", "1d8")), 16))
def _():
    ch = beast("medium", "reduce")
    off = dispatch(ch, "creature_end_status", cid="cr1", sid="reduce").state
    return card(ch), card(off), card(beast("medium", "bark", "bear"))[0]


@S.case("companion", "a companion with a weapon (small 1d6, medium 1d8) enlarged: 2d6; Strong Jaw on its bite 1d6+1: 1d8, then 2d6+1", ("2d6", "2d6+1"))
def _():
    from wp.model.character import Item
    ch = beast("medium", "enlarge", tier="companion")
    sword = Item(iid="w", name="Sword", kind="weapon", groups=("heavy_blades",), damage_small="1d6", damage_medium="1d8")
    ch = replace(ch, creatures=(replace(ch.creatures[0], inventory=(sword,)),))
    return sm.numbers(ch, ch.creatures[0])["attacks"][2]["damage"], card(beast("medium", "jaw", tier="companion"))[4][0]


if __name__ == "__main__":
    sys.exit(S.run())
