"""Package 58 P6 (GP27 / GP62): the attack rows of the combat tab (wp/app/attack_rows.py), numbers by hand from RULES:
- the hero of test_attack: BAB 5, Str 16 (+3), a longsword +1 (enhancement to attack and damage) held in one hand,
  long swords grade 6 (the grade 5 pick attack +1, weapons.md "Picks"): to-hit 5 + 3 + 1 + 1 = 10, damage 3 + 1 = 4.
- small size (+1 to hit, PF1 size table): 11; the dice of the small column (1d6), medium: 1d8 (Q421).
- the unarmed row is always there (combat.md "plus the unarmed attack always"): 5 + 3 = 8, damage 3.
- the hover lines name the sources (D-SRC): the item by its name, the weapon group by its title, never a raw id.
- the sword out of the hands: its row is gone, the unarmed row stays.
Run: python Wp_claude/tests/model/test_pkg58c.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.core import bonuses as bo  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.core.weapons import Pick, Weapon  # noqa: E402
from wp.model.character import Ability, AttackRecord, Character, Item, WeaponEntry  # noqa: E402

S = Suite("test_pkg58c")

SWORD = Item("sw", "longsword", kind="weapon", hands=1, in_hands=True, groups=("long_swords",),
             damage_small="1d6", damage_medium="1d8", crit_range=19,
             effects_off=(Effect(bo.ATTACK, 1, bo.ENHANCEMENT), Effect(bo.DAMAGE, 1, bo.ENHANCEMENT)))
LS = WeaponEntry(Weapon("long_swords", 2, 1, grades=6), "long swords", (Pick(5, "attack_1"), Pick(6, "crit_1")))


class Sess:
    def __init__(self, ch):
        self.character = ch


def hero(**kw):
    ab = dict(Character().abilities)
    ab["str"] = Ability(16)
    base = dict(level=5, bab=5, abilities=ab, in_combat=True, items=(SWORD,), weapons=(LS,),
                attacks=(AttackRecord("ls", "sw", "long_swords", "one"),))
    base.update(kw)
    return Character(**base)


def by_id(ch):
    return {r["id"]: r for r in ar.rows(Sess(ch)) if r["kind"] == "attack"}


def nums(r):
    return r["to_hit"], r["damage"], r["dice"]


S.case("medium", "longsword: to-hit 10, damage 4, dice 1d8; unarmed 8 / 3", ((10, 4, "1d8"), (8, 3)))(
    lambda: (nums(by_id(hero())["ls"]), nums(by_id(hero())["unarmed"])[:2]))

S.case("small", "small size: +1 to hit = 11, the small dice 1d6 (Q421)", (11, 4, "1d6"))(
    lambda: nums(by_id(hero(size="small"))["ls"]))


def _sources():
    r = by_id(hero())["ls"]
    hit = {label: (value, sources) for label, value, sources in r["hit_lines"]}
    dmg = {label: (value, sources) for label, value, sources in r["damage_lines"]}
    return (hit["bab"], hit["stat:str"], hit["enhancement"], hit["proficiency"], dmg["enhancement"],
            r["name"], r["type"])


S.case("sources", "hover lines: BAB 5, Str +3, enhancement +1 (longsword), proficiency +1 (long swords); the damage "
       "enhancement names the sword; a melee weapon",
       ((5, ()), (3, ()), (1, ("longsword",)), (1, ("long swords",)), (1, ("longsword",)), "longsword",
        "melee"))(_sources)

S.case("unheld", "the sword out of the hands: no sword row, the unarmed row stays", ["unarmed"])(
    lambda: sorted(by_id(hero(items=(replace(SWORD, in_hands=False),)))))

S.case("no-character", "no character open: no rows", ())(lambda: ar.rows(Sess(None)))

if __name__ == "__main__":
    sys.exit(S.run())
