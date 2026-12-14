"""Package 61 part 1 (owner answers 2026-12-10, numbers by hand from RULES/resources.md):
- answer 1, comfort max = 10 at every level, effects comfort_max still change it: level 1 / 3 /
  7 -> 10; an effect +2 -> 12; 13 comfort -> shown red (over max), a gain over the max is not refused; the exchange
  rate stays 1 comfort = 5 + 5 x level (level 3 -> 20).
- answer 4, spirit max = (level + Cha modifier) x 5, never below 0, then the bonuses: level 1, Cha mod +1 -> 10;
  level 3, Cha mod +2 -> 25; level 1, Cha mod -2 -> 0; level 1, Cha mod -2, bonus +3 -> 3.
- answer 2, base slots: a new character 5, the rule set Ranniag +3 -> 8 (no change, kept).
- the Sources rows add up to the totals and name the rule.
Run: python Wp_claude/tests/model/test_pkg61a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import training as tr  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import sources as so  # noqa: E402
from wp.model.character import Ability, Character  # noqa: E402
from wp.ui import tube_logic as tl  # noqa: E402

S = Suite("test_pkg61a")
MECH = {e["id"]: e for e in cs.load_shipped("mechanics").entries}


def hero(level=1, cha=10, **kw):
    ab = dict(Character().abilities)
    ab["cha"] = Ability(base=cha)
    return Character(level=level, abilities=ab, **kw)


def with_effect(ch, target, value):
    st = Status("p61", "p61", effects=(Effect(target, value),), active=True)
    return replace(ch, statuses=ch.statuses + (st,))


# ------------------------------------------------------------------ answer 1: comfort max 10
S.case("comfort-levels", "resources.md: comfort max 10 at level 1 / 3 / 7", (10, 10, 10))(
    lambda: tuple(dv.comfort_max(hero(level=n)) for n in (1, 3, 7)))
S.case("comfort-effect", "resources.md: an effect comfort_max +2 -> 12", 12)(
    lambda: dv.comfort_max(with_effect(hero(level=3), "comfort_max", 2)))
S.case("comfort-red", "resources.md Over max: 13 of 10 is shown red", (13, 10, True))(
    lambda: (lambda p: (p.current, p.max, tl.over_max(p.current, p.max)))(dv.comfort_pool(hero(comfort_current=13))))
S.case("comfort-not-blocked", "Over max: a fight gain from 9 (+4) -> 13, not refused", 13)(
    lambda: dispatch(hero(comfort_current=9, combat_morale_peak=5), "gain_fight_comfort").state.comfort_current)
S.case("comfort-rate", "training.md: the rate stays 5 + 5 x level: level 3 -> 20", 20)(
    lambda: tr.comfort_rate(3))
S.case("comfort-sources", "Sources: the rule row 10 + effect 2 = 12, the rows add up",
       (12, 12, "source.comfort_level", 10))(
    lambda: (lambda v: (v["total"], sum(r["value"] for r in v["rows"] if r["counted"]), v["rows"][0]["name"],
                        v["rows"][0]["value"]))(so.view(with_effect(hero(level=5), "comfort_max", 2), "comfort_max")))

# ------------------------------------------------------------------ answer 4: spirit max (level + Cha mod) x 5
S.case("spirit-1-p1", "resources.md: level 1, Cha mod +1 -> 10", 10)(lambda: dv.spirit_max(hero(1, 12)))
S.case("spirit-3-p2", "resources.md: level 3, Cha mod +2 -> 25", 25)(lambda: dv.spirit_max(hero(3, 14)))
S.case("spirit-1-m2", "resources.md: level 1, Cha mod -2 -> 0 (never below 0)", 0)(lambda: dv.spirit_max(hero(1, 6)))
S.case("spirit-floor-first", "resources.md: level 1, Cha mod -2 (base 0), bonus +3 -> 3", 3)(
    lambda: dv.spirit_max(hero(1, 6, spirit_bonuses=(("ring", 3),))))
S.case("spirit-penalty", "resources.md: level 1, Cha mod -1 (base 0), penalty -2 -> 0", 0)(
    lambda: dv.spirit_max(hero(1, 8, spirit_bonuses=(("curse", -2),))))
S.case("spirit-sources", "Sources: the rule row 25 names the rule, the rows add up to 25", (25, 25, "source.spirit_base"))(
    lambda: (lambda v: (v["total"], sum(r["value"] for r in v["rows"] if r["counted"]), v["rows"][0]["name"]))(
        so.view(hero(3, 14), "spirit_max")))

# ------------------------------------------------------------------ answer 2: base slots (no change)
S.case("base-start", "gear.md / training.md: a new character has 5 base slots", 5)(lambda: dv.base_slots(Character()))
S.case("base-ranniag", "modules.md Ranniag: +3 -> 8", 8)(
    lambda: dv.base_slots(dispatch(Character(), "catalog_add", kind="mechanics", entry=MECH["ranniag"]).state))

if __name__ == "__main__":
    sys.exit(S.run())
