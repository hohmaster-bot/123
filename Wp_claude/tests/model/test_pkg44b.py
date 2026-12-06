"""Package 44 P3 (owner decision 4): status damage dice (RULES/combat.md "Dice: who rolls", D41). The program rolls
Status.per_tick_dice at every zero-initiative tick through ONE injectable random source (wp/core/dice.using); here a
fake roller gives the dice, so every number is by hand.
Hero: HP 20 (one die roll 20), balance 5, every stat 10.
Run: python Wp_claude/tests/model/test_pkg44b.py"""
import os
import random
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.app import views as vw  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import schema  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core import dice  # noqa: E402
from wp.core.damage import Reductions  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg44b")
TMP = tempfile.mkdtemp(prefix="wp_p44b_")


class Fake:
    """A fake roller: gives the queued numbers in order (and records the die sizes asked)."""

    def __init__(self, *values):
        self.values = list(values)
        self.sizes = []

    def randint(self, a, b):
        self.sizes.append(b)
        return self.values.pop(0)


def hero(*statuses, **kw):
    base = dict(hp_rolls=(20,), hp_current=20, balance_current=5, statuses=tuple(statuses))
    base.update(kw)
    return Character(**base)


def bleeding(**kw):
    base = dict(name="Bleeding", sid="bleeding", duration="ticks", full_ticks=3)
    base.update(kw)
    return Status(**base)


def run(ch, *steps):
    for n, p in steps:
        ch = dispatch(ch, n, **p).state
    return ch


def on(st):
    return run(hero(), ("add_status", {"status": st, "active": True}))


def refused(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "accepted"


# ---------------------------------------------------------------- the dice text
S.case("parse", "decision 4: dice texts 1d4 / d6 / 2d6+1 / 3d8-2 -> (count, size, bonus)",
       ((1, 4, 0), (1, 6, 0), (2, 6, 1), (3, 8, -2)))(
    lambda: tuple((d.count, d.size, d.bonus) for d in map(dice.parse, ("1d4", "d6", " 2d6 + 1 ", "3d8-2"))))
S.case("bad-text", "decision 4: bad dice texts are refused (abc, 0d4, 1d0, 1d4+, 2x6)", (False,) * 5)(
    lambda: tuple(dice.valid(t) for t in ("abc", "0d4", "1d0", "1d4+", "2x6")))
S.case("add-refused", "decision 4: add_status with a bad dice text is refused with a message (reason bad_dice)",
       "bad_dice")(lambda: refused(lambda: on(bleeding(per_tick_dice="1q4"))))
S.case("edit-refused", "decision 4: the status form (edit_entry) refuses a bad dice text; a good one is kept",
       ("bad_dice", "2d6+1"))(
    lambda: (refused(lambda: run(on(bleeding()), ("edit_entry", {"collection": "statuses", "oid": "bleeding",
                                                                  "per_tick_dice": "two dice"}))),
             run(on(bleeding()), ("edit_entry", {"collection": "statuses", "oid": "bleeding",
                                                 "per_tick_dice": "2d6+1"})).statuses[0].per_tick_dice))
S.case("catalog-schema", "decision 4: the statuses catalog checks the dice text (field_type for 'abc'; '1d4' and '' ok)",
       ("field_type", None, None))(
    lambda: tuple((schema.check("statuses", {"id": "b", "name": "B", "per_tick_dice": t}) or (None,))[0]
                  for t in ("abc", "1d4", "")))


# ---------------------------------------------------------------- the roll at the tick
def _bleed_1d4():
    ch = on(bleeding(per_tick_dice="1d4"))
    fake = Fake(3)
    with dice.using(fake):
        after = run(ch, ("tick", {}))
    return after.hp_current, fake.sizes, after.log[-1].result["dice"]


# 1d4 rolls 3: HP 20 - 3 = 17; one d4 asked; the journal line names "1d4 = 3"
S.case("bleed-1d4", "decision 4: bleeding 1d4 rolling 3 -> HP 20 -> 17 at the tick; the journal names 1d4 = 3",
       (17, [4], ("bleeding 1d4 = 3 (3)",)))(_bleed_1d4)


def _two_d6():
    ch = on(bleeding(per_tick_dice="2d6+1"))
    with dice.using(Fake(2, 5)):
        after = run(ch, ("tick", {}))
    return after.hp_current, after.log[-1].result["dice"]


# 2 + 5 + 1 = 8: HP 20 - 8 = 12
S.case("bleed-2d6", "decision 4: 2d6+1 rolling 2 and 5 -> 8: HP 20 -> 12", (12, ("bleeding 2d6+1 = 8 (2, 5)",)))(_two_d6)


def _fixed():
    ch = on(bleeding(per_tick_hp=-2))
    fake = Fake()
    with dice.using(fake):
        after = run(ch, ("tick", {}))
    return after.hp_current, fake.sizes, after.log[-1].result["dice"]


# the fixed per_tick_hp keeps working, nothing rolled: 20 - 2 = 18
S.case("fixed", "decision 4: the fixed per_tick_hp -2 still works (HP 20 -> 18), nothing rolled", (18, [], ()))(_fixed)


def _both():
    ch = on(bleeding(per_tick_hp=-2, per_tick_dice="1d4"))
    with dice.using(Fake(3)):
        return run(ch, ("tick", {})).hp_current


# one status with both: one damage item 2 + 3 = 5: 20 - 5 = 15
S.case("fixed-and-dice", "decision 4: per_tick_hp -2 and 1d4 rolling 3 on one status -> 5 (HP 15)", 15)(_both)


def _order(dot):
    ch = on(dot)
    red = Reductions(flat={"fire": 2})
    with dice.using(Fake(4)):
        after = run(ch, ("tick", {"reductions": red}))
    return after.hp_current


# the same order and reductions as the fixed damage: 4 fire - 2 flat = 2 -> HP 18 both ways
S.case("same-reductions", "decision 4: the dice damage is reduced like the fixed one: 1d4 rolling 4 and fixed -4, "
       "fire, flat 2 -> HP 18 both", (18, 18))(
    lambda: (_order(bleeding(per_tick_dice="1d4", dot_type="fire")), _order(bleeding(per_tick_hp=-4, dot_type="fire"))))


def _temp():
    ch = run(on(bleeding(per_tick_dice="1d4")), ("set_temp_hp", {"value": 2}))
    with dice.using(Fake(3)):
        after = run(ch, ("tick", {}))
    return after.temp_hp, after.hp_current


# temp HP first like every hit: 3 -> 2 temp HP, 1 HP: HP 19
S.case("temp-first", "decision 4: temp HP take the dice damage first: 2 temp, roll 3 -> temp 0, HP 19", (0, 19))(_temp)


def _inactive():
    ch = run(on(bleeding(per_tick_dice="1d4")), ("remove_status", {"sid": "bleeding"}))
    fake = Fake()
    with dice.using(fake):
        after = run(ch, ("tick", {}))
    return after.hp_current, fake.sizes


S.case("inactive", "decision 4: an inactive status rolls nothing (HP 20, no die)", (20, []))(_inactive)


def _seeded():
    out = []
    for _ in range(2):
        with dice.using(random.Random(7)):
            out.append(run(on(bleeding(per_tick_dice="2d6")), ("tick", {})).hp_current)
    return out[0] == out[1], 8 <= out[0] <= 18


S.case("seed", "decision 4: one random source: the same seed gives the same HP; 2d6 leaves 20 - (2..12) = 8..18",
       (True, True))(_seeded)


def _undo():
    d = tempfile.mkdtemp(dir=TMP)
    s = sm.Session(os.path.join(d, "c"), os.path.join(d, "u"), lambda: 1000.0)
    s.new("hero", on(bleeding(per_tick_dice="1d4")))
    with dice.using(Fake(3)):
        s.dispatch("tick")
    hit = s.character.hp_current
    s.undo()
    return hit, s.character.hp_current, s.character.statuses[0].remaining


S.case("undo", "decision 4: undo of the tick restores HP 17 -> 20 and the duration 3", (17, 20, 3))(_undo)


def _view():
    ch = on(bleeding(per_tick_dice="1d4"))
    e = next(x for x in vw.statuses(ch)["container"].entries if x.eid == "bleeding")
    return e.per_tick_dice


S.case("view", "decision 4: the statuses view gives the dice text for the hover", "1d4")(_view)


def _catalog():
    st = convert.status_from_entry({"id": "b", "name": "Bleed", "duration": "ticks", "full_ticks": 2,
                                    "per_tick_dice": "1d6"}, "b")
    return st.per_tick_dice


S.case("catalog", "decision 4: a catalog status brings its dice text", "1d6")(_catalog)

if __name__ == "__main__":
    sys.exit(S.run())
