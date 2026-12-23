"""Package 83 part E: the attacks and maneuvers everybody has. Numbers by hand from RULES/combat.md "Standard attacks
and maneuvers": BAB 2, Str +2, medium: CMB 4; trip 4, with a sword (mastery +1) 5, with the fist 4, with an axe
without the qualification 0; a status +2 to CMB: 6 / 7 / 6 / 2; +2 to trip limited to the sword: only the sword 7.
The example of the package counts the fist at +4: the fist of a character qualified with it (level 4; RULES/weapons.md
Q20: an untrained fist takes -4).
Run: python Wp_claude/tests/model/test_p83g.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import wp.commands  # noqa: E402,F401
from wp.commands import dispatch  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.model import standard as std  # noqa: E402
from wp.model import stats_view as stv  # noqa: E402
from wp.model.character import Item  # noqa: E402

S = Suite("test_p83g")


def fighter():
    """BAB 2 (typed), Str 14; a sword of the group "blades" (mastery +1 to hit) in one hand, an axe of a group never
    trained in the other; the fist is trained to the level it needs."""
    ch = factory.new_character()
    ch = dispatch(ch, "set_mastery", wid="blades", grades=5, entry={"id": "blades", "name": "Blades"}).state
    ch = dispatch(ch, "set_mastery_pick", wid="blades", slot=5, bonus="attack_1").state
    ch = dispatch(ch, "set_mastery", wid="unarmed_combat", grades=4).state
    ch = replace(ch, bab=2, abilities=dict(ch.abilities, str=replace(ch.abilities["str"], base=14)))
    sword = Item(iid="sw", name="Sword", kind="weapon", groups=("blades",), in_hands=True, hand="right",
                 damage_medium="1d8", wkind="longsword")
    axe = Item(iid="ax", name="Axe", kind="weapon", groups=("axes",), in_hands=True, hand="left",
               damage_medium="1d8", wkind="battleaxe", required_level=4)
    return replace(ch, items=ch.items + (sword, axe))


def trip(ch):
    """(without a weapon, with every armed thing) of the trip."""
    return std.number(ch, "trip"), tuple(std.number(ch, "trip", r) for r in std.armed(ch))


def status(ch, *effects, **more):
    st = Status("Boost", sid="b", effects=tuple(effects), active=True, **more)
    return replace(ch, statuses=ch.statuses + (st,))


@S.case("cmb", "without a weapon 4; the sword 5, the axe 0, the fist 4", (4, 4, (5, 0, 4)))
def _():
    ch = fighter()
    return (stv.cmb(ch).total,) + trip(ch)


@S.case("status", "+2 to CMB from a status: 6 / 7 / 2 / 6; the same type to the trip does not add", (
        (6, (7, 2, 6)), (6, (7, 2, 6))))
def _():
    ch = fighter()
    up = status(ch, Effect("cmb", 2, btype="competence"))
    twice = status(up, Effect("maneuver:trip", 2, btype="competence"))
    return trip(up), trip(twice)


@S.case("limited", "+2 to trip limited to the sword: only the sword (7), only the trip", ((4, (7, 0, 4)), (4, (5, 0, 4))))
def _():
    ch = fighter()
    up = status(ch, Effect("maneuver:trip", 2, weapon="sw"))
    return trip(up), (std.number(up, "disarm"), tuple(std.number(up, "disarm", r) for r in std.armed(up)))


@S.case("press", "in combat the actions of the maneuver are spent and the iteration moves: the next one is -5", (
        (1, 1, 0), (0, 2, -5), (-1, (0, -5, -1))))
def _():
    ch = replace(fighter(), in_combat=True, actions_current=3)
    a = dispatch(ch, "use_standard", mid="grapple")
    b = dispatch(a.state, "use_standard", mid="trip")
    return ((actions_current(a.state), a.state.iterative_count, a.info["iterative"]),
            (actions_current(b.state), b.state.iterative_count, b.info["iterative"]), trip(a.state))


@S.case("out", "out of combat a press changes nothing; an unknown maneuver is refused", (True, "no_maneuver"))
def _():
    ch = fighter()
    same = dispatch(ch, "use_standard", mid="trip").state == ch
    try:
        dispatch(ch, "use_standard", mid="nothing")
    except wp.commands.base.CommandError as e:
        return same, e.reason


@S.case("aggressive", "the aggressive attack: -2 AC for one round, renewed and never twice; the aimed one none", (
        1, -2, 1, 0))
def _():
    ch = replace(fighter(), in_combat=True, actions_current=3)
    rid = std.armed(ch)[0].rid
    a = dispatch(ch, "use_attack", rid=rid, way="aggressive", label="Aggressive").state
    b = dispatch(a, "use_attack", rid=rid, way="aggressive", label="Aggressive").state
    found = [s for s in b.statuses if s.source == "way:aggressive"]
    c = dispatch(ch, "use_attack", rid=rid, way="aimed").state
    return len(found), found[0].effects[0].value, found[0].remaining, len(c.statuses) - len(ch.statuses)


@S.case("aimed", "N of the aimed attack: 1, from level 4 two, from 8 three", (1, 1, 2, 2, 3, 4))
def _():
    ch = factory.new_character()
    return tuple(std.aimed(replace(ch, level=n)) for n in (1, 3, 4, 7, 8, 12))


if __name__ == "__main__":
    sys.exit(S.run())
