"""Package 61 part 2 (owner answers 2026-12-10, numbers by hand from RULES):
- answer 6, the heavy load (gear.md "Weight", the old document (Nagruzka)): above the light threshold up to the
  maximum: Dex + dodge at most +2, speed -10 ft, the armor check penalty worse by 2 (only the skills that take it).
  Str 10: light max 59 L, maximum 109 L. 59 L -> nothing changes; 80 L -> speed 20 - 10 = 10, Dex 18 (+4) -> dodge +2,
  climb (armor penalty) -2, with armor -3 -> -5; a skill without the armor penalty unchanged; above the maximum
  (120 L) the same, not twice. Sources name the heavy load (key source.heavy_load) in the skill, speed and AC.
Run: python Wp_claude/tests/model/test_pkg61b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.core import ac as acm  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.core.skills import Skill  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sources as so  # noqa: E402
from wp.model.character import Ability, Character, Item  # noqa: E402

S = Suite("test_pkg61b")
CLIMB = Skill("climb", "str", armor_penalty_applies=True)
LORE = Skill("lore", "int")


def hero(load_l=0, dex=10, armor_pen=0, **kw):
    ab = dict(Character().abilities)
    ab["dex"] = Ability(base=dex)
    items = ()
    if load_l:
        items += (Item("rock", "rock", slot="back", weight_l=load_l),)
    if armor_pen:
        items += (Item("ar", "ar", equipped=True, armor=2, skill_penalty=armor_pen),)
    return Character(abilities=ab, items=items, skills=(CLIMB, LORE), base_speed=20, **kw)


def dodge(ch):
    return dict(acm.parts(dv.ac_input(ch))).get(bo.DODGE, 0)


def names(ch, number):
    return [r["name"] for r in so.view(ch, number)["rows"] if r["counted"]]


def value(ch, number, name):
    return sum(r["value"] for r in so.view(ch, number)["rows"] if r["counted"] and r["name"] == name)


# ------------------------------------------------------------------ the three parts
S.case("light-none", "gear.md: 59 L (light max, Str 10): speed 20, dodge +4, climb 0", (20, 4, 0))(
    lambda: (lambda c: (dv.speed(c), dodge(c), dv.skill_bonus(c, "climb")))(hero(59, 18)))
S.case("heavy-speed", "gear.md (package 61): 80 L -> speed 20 - 10 = 10", 10)(lambda: dv.speed(hero(80)))
S.case("heavy-dodge", "gear.md (package 61): 80 L, Dex 18 (+4) -> Dex + dodge at most +2", 2)(lambda: dodge(hero(80, 18)))
S.case("heavy-climb", "gear.md (package 61): 80 L -> climb (armor penalty) -2", -2)(
    lambda: dv.skill_bonus(hero(80), "climb"))
S.case("heavy-armor", "gear.md (package 61): armor -3 and 80 L -> climb -5", -5)(
    lambda: dv.skill_bonus(hero(80, armor_pen=-3), "climb"))
S.case("heavy-lore", "gear.md (package 61): a skill without the armor penalty is unchanged at 80 L", 0)(
    lambda: dv.skill_bonus(hero(80), "lore"))
S.case("over-once", "gear.md (package 61, Q441): 120 L (above the maximum 109) -> speed 10, dodge 2, climb -2",
       (10, 2, -2))(lambda: (lambda c: (dv.speed(c), dodge(c), dv.skill_bonus(c, "climb")))(hero(120, 18)))

# ------------------------------------------------------------------ the Sources name the heavy load
S.case("src-skill", "Sources of climb: the armor row -3 and the heavy load row -2, total -5",
       (-3, -2, -5))(lambda: (lambda c: (value(c, "skill:climb", "source.skill_armor"),
                                         value(c, "skill:climb", "source.heavy_load"),
                                         so.view(c, "skill:climb")["total"]))(hero(80, armor_pen=-3)))
S.case("src-speed", "Sources of speed: base 20 + heavy load -10 = 10", (20, -10, 10))(
    lambda: (lambda c: (value(c, "speed", "source.base_speed"), value(c, "speed", "source.heavy_load"),
                        so.view(c, "speed")["total"]))(hero(80)))
S.case("src-light", "Sources at 59 L: no heavy load row in climb and speed", (False, False))(
    lambda: ("source.heavy_load" in names(hero(59), "skill:climb"), "source.heavy_load" in names(hero(59), "speed")))


def _ac_rows():
    c = hero(80, 18)
    from wp.core import ac_zones as acz
    from wp.model import ac_zones_view as zv
    lost = zv.rules(c).dex_loss_cells
    out = []
    for cell in acz.CELLS:
        v = so.view(c, "ac:" + cell)
        out.append((cell in lost, sum(r["value"] for r in v["rows"] if r["counted"]) == v["total"],
                    value(c, "ac:" + cell, "source.heavy_load")))
    return sorted(set(out))


S.case("src-ac", "Sources of every AC cell: the rows add up; the heavy load row -2 (dodge +4 capped to +2) where Dex "
       "counts, none in the cells that lose Dex", [(False, True, -2), (True, True, 0)])(_ac_rows)

if __name__ == "__main__":
    sys.exit(S.run())
