"""Package 73 A: a hit from parts (RULES/resources.md "A hit from parts", UI/DESIGN_SYSTEM.md 10.3, L1). Expected numbers
by hand from the rules. Run: python Wp_claude/tests/model/test_pkg73a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.damage import Pool, Reductions  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model.character import Character, Feat, ResourcePool  # noqa: E402

S = Suite("test_pkg73a")
OWNER = ((2, "fire", "bludgeoning"), (1,), (3, "str:drain"))       # 2 | ogon' | drobyashchee; 1 | -; 3 | Sila | istoshchenie


def hero(*effects, **kw):
    kw = dict(dict(hp_current=20, balance_current=20), **kw)
    return Character(feats=(Feat("guard", "guard", effects=tuple(effects)),) if effects else (), **kw)


def hit(ch, rows, **kw):
    return dispatch(ch, "take_hit", rows=rows, **kw)


def diff(a, b):
    """(HP, balance, OT, pain, Str damage, Str drain) changes."""
    pain = lambda c: sum(e.amount for e in c.pain.entries) if hasattr(c.pain, "entries") else 0     # noqa: E731
    return (b.hp_current - a.hp_current, b.balance_current - a.balance_current, b.trauma - a.trauma, pain(b) - pain(a),
            b.abilities["str"].damage - a.abilities["str"].damage, b.abilities["str"].permanent - a.abilities["str"].permanent)


def run(ch, rows, **kw):
    r = hit(ch, rows, **kw)
    rep = r.info["report"]
    return diff(ch, r.state)[:2] + (rep.overflow, rep.pain_added) + diff(ch, r.state)[4:]


S.case("owner", "the owner's example: HP -(2+1), balance -(2+1+3*3) = -12, no overflow, Str drain 3",
       (-3, -12, 0, 0, 0, 3))(lambda: run(hero(), OWNER))
S.case("owner-pain", "the same with balance 5: -5, 12 - 5 = 7 into OT, ONE pain for the whole hit",
       (-3, -5, 7, 1, 0, 3))(lambda: run(hero(balance_current=5), OWNER))
S.case("one-record", "one hit = one journal line of the kind damage, with its parts", (1, "take_hit", "damage", OWNER))(
    lambda: (lambda c: (len(c.log), c.log[-1].command, c.log[-1].kind, c.log[-1].params["rows"]))(hit(hero(), OWNER).state))
S.case("damage-2", "stats.md: 2 stat damage = balance -4, HP untouched", (0, -4, 0, 0, 2, 0))(
    lambda: run(hero(), ((2, "str:damage"),)))
S.case("kind-default", "a stat without a kind = its damage", (0, -2, 0, 0, 1, 0))(lambda: run(hero(), ((1, "str"),)))
S.case("other", "Q505 (assumption): 'other' lowers the stat like damage and takes no balance", (0, 0, 0, 0, 3, 0))(
    lambda: run(hero(), ((3, "str:other"),)))

DR = Effect("dr", 4)
FIRE = Effect("resist:fire", 6)
BLUNT = Effect("resist:bludgeoning", 1)
S.case("bigger-resist", "one reduction per row, the bigger: DR 4, fire 6 on 10 fire+bludgeoning -> 4", (-4, -4, 0, 0, 0, 0))(
    lambda: run(hero(DR, FIRE), ((10, "fire", "bludgeoning"),)))
S.case("bigger-dr", "DR 4 beats bludgeoning 1: 10 -> 6, never 4 + 1", (-6, -6, 0, 0, 0, 0))(
    lambda: run(hero(DR, BLUNT), ((10, "bludgeoning"),)))
S.case("per-row", "each row has its own: 10 slashing - 4, 10 fire - 6, 3 without a type - 0 = 6 + 4 + 3 = 13",
       (-13, -13, 0, 0, 0, 0))(lambda: run(hero(DR, FIRE), ((10, "slashing"), (10, "fire"), (3,))))
S.case("dr-not-fire", "DR works only on a physical type: 10 fire with DR 4 -> 10", (-10, -10, 0, 0, 0, 0))(
    lambda: run(hero(DR), ((10, "fire"),)))
S.case("skip", "the gear: the fire resistance off -> DR 4 works (10 -> 6); both off -> 10", (-6, -10))(
    lambda: (run(hero(DR, FIRE), ((10, "fire", "bludgeoning"),), skip=("resist:fire",))[0],
             run(hero(DR, FIRE), ((10, "fire", "bludgeoning"),), skip=("resist:fire", "dr"))[0]))
S.case("stat-resist", "a stat row with a type: 5 fire Str damage, fire 3 -> Str 2, balance -4 (Q506)", (0, -4, 0, 0, 2, 0))(
    lambda: run(hero(Effect("resist:fire", 3)), ((5, "fire", "str:damage"),)))
S.case("percent", "a signed percent of a type: fire +50%: 10 -> 15; fire immune with a cold row: 0 + 5",
       (-15, -5))(lambda: (run(hero(Effect("percent:fire", 50), hp_current=30), ((10, "fire"),))[0],
                           run(hero(Effect("percent:fire", -100)), ((10, "fire"), (5, "cold")))[0]))
S.case("temp", "temporary HP take the HP rows only: temp 5, 4 fire + 3 + 2 Str -> HP -2, balance -(2 + 4)", (-2, -6, 0))(
    lambda: (lambda c: (c.hp_current - 20, c.balance_current - 20, c.temp_hp))(
        hit(hero(temp_hp=5), ((4, "fire"), (3,), (2, "str:damage"))).state))


def _absorber(types, row):
    ch = hero(Effect("absorber:pool:g", 1, note=types), pools=(ResourcePool("g", "g", 10, 10),))
    r = hit(ch, (row,))
    return r.state.hp_current - 20, r.state.pools[0].current - 10


S.case("absorber", "a typed absorber (lightning) takes a lightning + fire row, not a fire one and not one without a type",
       ((0, -4), (-4, 0), (-4, 0)))(
    lambda: (_absorber("lightning", (4, "fire", "lightning")), _absorber("lightning", (4, "fire")),
             _absorber("lightning", (4,))))


def _cap():
    """Combat: the balance cap falls by 1 for a hit that reached HP, not for stat damage alone (Q450)."""
    ch = dispatch(hero(), "start_combat").state
    return (hit(ch, ((1,),)).state.balance_cap_hits, hit(ch, ((1, "str:damage"),)).state.balance_cap_hits,
            hit(ch, OWNER).state.balance_cap_hits)


S.case("cap", "in combat the cap falls by 1 once per hit with HP loss; stat damage alone does not lower it", (1, 0, 1))(_cap)


def _refused(rows):
    try:
        hit(hero(), rows)
    except CommandError as e:
        return e.reason
    return "ok"


S.case("refusals", "a negative number, an unknown tag, two stats in a row", ("damage_must_0", "unknown_damage_type", "hit_two_stats"))(
    lambda: (_refused(((-1,),)), _refused(((1, "jam"),)), _refused(((1, "str:damage", "dex:drain"),))))
S.case("one-row", "take_damage is the one-row case: 10 slashing with DR 4 and a typed 5 -> the bigger 5 -> 5", (-5, -6))(
    lambda: (dispatch(hero(DR), "take_damage", amount=10, dtype="slashing", reductions=Reductions(flat={"slashing": 5}))
             .state.hp_current - 20, dispatch(hero(DR), "take_damage", amount=10).state.hp_current - 20))
S.case("note", "the text of a drain is kept with its entry", (3, "ten'"))(
    lambda: hit(hero(), OWNER, note="ten'").state.abilities["str"].drain_notes[-1][1:])
S.case("zero", "nothing in, nothing changed, no journal line", 0)(lambda: len(hit(hero(), ((0, "fire"),)).state.log))

if __name__ == "__main__":
    sys.exit(S.run())
