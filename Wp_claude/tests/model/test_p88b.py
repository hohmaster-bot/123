"""Package 88 part B1 / B4: a resource that rises and falls by itself in a combat (model/gauge.py): every cause, its own line of the
combat log, one undo with the press, the switches of the player; what a round without a movement gives.
Run: python Wp_claude/tests/model/test_p88b.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import journal_text as jt  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect, OneShot, Status  # noqa: E402
from wp.core.resource_types import ResourcePool  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Feat  # noqa: E402

S = Suite("test_p88b")
TMP = tempfile.mkdtemp(prefix="wp_p88b_")
AUTO = ("moved", "hit", "vulnerable", "flanked", "empty", "still", "zero")
BLOOD = Status(name="Blood", sid="blood", active=False, this_round=True, standing="yes",
               effects=(Effect("damage", "stacks"),), one_shot=(OneShot("temp_hp", 0),))
N = [0]


def hero(pace=0, off=("zero",), blood=False, level=3, fight=True, **kw):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "characters"), os.path.join(TMP, str(N[0]), "settings"))
    s.new("Actor")
    s.character = replace(s.character, level=level, hp_rolls=(20,) * level, hp_current=40, balance_bonus=20, balance_current=20, pools=(
        ResourcePool("pace", "Pace", "level + 1", pace, auto=AUTO, auto_off=off),), **kw)
    if blood:
        s.character = replace(s.character, statuses=(BLOOD,), feats=(Feat("blood_f", "Blood", on_still=(
            ("amount", "level + pool:pace"), ("condition", "pool_ge:pace:1"), ("status", "blood"))),))
    if fight:
        assert s.dispatch("start_combat").ok
    return s


def pace(s):
    return s.character.pools[0].current


def run(s, *commands):
    out = []
    for c in commands:
        name, params = c if isinstance(c, tuple) else (c, {})
        r = s.dispatch(name, **params)
        assert r.ok, (name, r.reason, r.params)
        out.append(pace(s))
    return out


def mark(sid):
    return ("add_status", {"status": Status(name=sid, sid=sid, active=False), "active": True})


@S.case("moved", "+1 a movement, never above level + 1 = 4", [1, 2, 3, 4, 4])
def _():
    return run(hero(), *["move"] * 5)


@S.case("above", "a value above the maximum put by hand is not lowered by a movement", [9])
def _():
    return run(hero(9), "move")


@S.case("no combat", "out of combat nothing moves it: a movement, a damage", [2, 2])
def _():
    return run(hero(2, fight=False), "move", ("take_damage", {"amount": 3}))


@S.case("hit", "-1 a received damage: HP; temporary HP; the balance alone; 0 damage takes nothing; never below 0", [2, 1, 0, 0, 0])
def _():
    s = hero(3)
    out = run(s, ("take_damage", {"amount": 3}))
    s.character = replace(s.character, temp_hp=50)
    out += run(s, ("take_damage", {"amount": 3}), ("damage_to_balance", {"amount": 2}), ("damage_to_balance", {"amount": 2}))
    return out + run(hero(0), ("take_damage", {"amount": 1}))


@S.case("prices", "a price paid by the character is no received damage", [3, 3])
def _():
    return run(hero(3), ("spend_balance", {"n": 2}), ("pay_hp_cost", {"amount": 2}))


@S.case("vulnerable", "-1 for a Vulnerability received, once more for the next one, nothing when it goes", [3, 3])
def _():
    return run(hero(4), mark("vulnerability"), ("remove_status", {"sid": "vulnerability"}))


@S.case("rounds", "a round with a movement keeps it; flanked at the start of a round -1; without a movement everything goes", [3, 3, 3, 2, 0])
def _():
    return run(hero(2), "move", "tick", mark("flanked"), *[])[:3] + run(moved_flanked(), "tick") + run(hero(3), "tick")


def moved_flanked():
    s = hero(2)
    run(s, "move", mark("flanked"))
    return s


@S.case("empty", "the balance goes to 0 and further into the trauma: everything", [0])
def _():
    return run(hero(4), ("damage_to_balance", {"amount": 25}))


@S.case("zero", "the setting 'zero at the zero initiative' is off by default; on: a round with a movement ends at 0 too", [2, 0])
def _():
    out = []
    for off in (("zero",), ()):
        s = hero(1, off)
        run(s, "move")
        out += run(s, "tick")
    return out


@S.case("switch", "every cause can be switched off and on again", (["moved", "zero"], [1, 1], [2]))
def _():
    s = hero(1)
    assert s.dispatch("set_pool_rule", pid="pace", rule="moved", on=False).ok
    off = sorted(s.character.pools[0].auto_off)
    first = run(s, "move", "move")
    assert s.dispatch("set_pool_rule", pid="pace", rule="moved", on=True).ok
    return off, first, run(s, "move")


@S.case("log", "its own line of the combat log in words, one undo with the press, cancelled alone", (
    ["move", "gauge"], "Pace +1: \u0434\u0432\u0438\u0436\u0435\u043d\u0438\u0435", (1, 0), 0))
def _():
    s = hero()
    n = len(s.fight_lines())
    run(s, "move")
    lines = s.fight_lines()[n:]
    said = jt.text(lines[1].entries[0], "ru", s.character)
    assert s.fight_turn_line(lines[1].lid).ok
    alone = (s.character.moves_round, pace(s))
    s.undo()
    s.undo()
    return [x.command for x in lines], said, alone, pace(s) + s.character.moves_round


@S.case("blood", "level 3, pace 2, no movement: 5 temporary HP and +5 to the damage, then the pace goes; it lasts one round", (
    (5, 5, 0), (0, 0, 0)))
def _():
    s = hero(2, blood=True)
    out = []
    for _n in range(2):
        run(s, "tick")
        st = s.character.statuses[0]
        out.append((dv.temp_hp_total(s.character), st.stacks if st.active else 0, pace(s)))
    return tuple(out)


@S.case("blood again", "pace 0: nothing; a round with a movement: nothing; two still rounds in a row, pace given back by hand: both times", (
    0, 0, [5, 6]))
def _():
    s = hero(0, blood=True)
    run(s, "tick")
    t = hero(1, blood=True)
    run(t, "move", "tick")
    u, out = hero(2, blood=True), []
    for n in (2, 3):
        u.character = replace(u.character, pools=(replace(u.character.pools[0], current=n),))
        run(u, "tick")
        out.append(dv.temp_hp_total(u.character))
    return dv.temp_hp_total(s.character), dv.temp_hp_total(t.character), out


if __name__ == "__main__":
    sys.exit(S.run())
