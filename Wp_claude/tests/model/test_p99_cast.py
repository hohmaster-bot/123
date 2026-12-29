"""Queue task 70, point 0 (the owner, 29 Dec 2026): a cast of one round goes on into the next round; the overload = the actions of the
cast and only in a fight. Numbers by hand from RULES/combat.md "The price of a cast". Run: python Wp_claude/tests/model/test_p99_cast.py"""
import os
import sys
from dataclasses import replace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.core import damage as dm  # noqa: E402
from wp.model.character import Character, Spell  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p99_cast")
WOLF = {"id": "wolf", "name": "Wolf", "hp_max": 13}
CALLS = {"entry": WOLF, "count": 2, "rounds": 5}


def hero(text="1 round", fight=True, circle=1, caster="mana", **more):
    ch = replace(Character(), caster=caster, level=5, mana=dm.Pool(9, 9), balance_current=9, slots={1: dm.Pool(3, 3)},
                 spells=(Spell("s", "Summon Monster I", circle, casting_time=text, **more),))
    return dispatch(ch, "start_combat").state if fight else ch


def cast(ch, **more):
    return dispatch(ch, "cast_spell", spid="s", **more)


def state(ch):
    return actions_current(ch), ch.casting.get("left", 0), len(ch.creatures)


@S.case("split", "3 actions now, 1 at the start of the next round; the two wolves come then", ((0, 1, 0), (2, 0, 2), "Summon Monster I"))
def _():
    a = cast(hero(), calls=CALLS).state
    r = dispatch(a, "tick")
    return state(a), state(r.state), r.info.get("cast_done")


@S.case("fresh", "the creatures of a finished cast have all their rounds before them", (5, 5))
def _():
    ch = dispatch(cast(hero(), calls=CALLS).state, "tick").state
    return tuple(c.rounds_left for c in ch.creatures)


@S.case("part", "one action was left: 1 now, 3 in the next round; none left: 4, so 3 and then 1", ((0, 3), (0, 0), (0, 4), (0, 1), (2, 0)))
def _():
    a = cast(dispatch(hero(), "spend_actions", n=2).state).state
    b = cast(dispatch(hero(), "spend_actions", n=3).state).state
    c = dispatch(b, "tick").state
    return tuple(state(x)[:2] for x in (a, dispatch(a, "tick").state, b, c, dispatch(c, "tick").state))


@S.case("full", "a full round is 3 actions and is finished at once", (0, 0, 2))
def _():
    return state(cast(hero("1 full-round action"), calls=CALLS).state)


@S.case("stop", "broken off: nothing comes, the mana stays paid; nothing to break off = refused", ({}, 0, 8, "nothing_cast"))
def _():
    ch = dispatch(cast(hero(), calls=CALLS).state, "stop_cast").state
    after = dispatch(ch, "tick").state
    try:
        dispatch(ch, "stop_cast")
        why = ""
    except CommandError as e:
        why = e.reason
    return ch.casting, len(after.creatures), ch.mana.current, why


@S.case("fight-over", "the end of the fight clears it", ({}, 0))
def _():
    ch = dispatch(cast(hero(), calls=CALLS).state, "end_combat").state
    return ch.casting, len(ch.creatures)


@S.case("peace", "outside a fight: the creatures at once, no overload whatever the time, the mana is paid", ((0, 2, 8), 0, 0))
def _():
    ch = cast(hero(fight=False), calls=CALLS).state
    slow = cast(hero("10 minutes", fight=False)).state
    slot = cast(hero("1 standard action", fight=False, caster="slots")).state
    return (ch.overload, len(ch.creatures), ch.mana.current), slow.overload, slot.overload


@S.case("overload", "in a fight, a mana spell of circle 1: free 0, immediate 0, swift 1, standard 2, full 3, one round 4, rounds and hours 4",
        (0, 0, 1, 2, 3, 4, 4, 4, 4))
def _():
    return tuple(cast(hero(t)).state.overload for t in ("1 free action", "1 immediate action", "1 swift action", "1 standard action",
                                                       "1 full round", "1 round", "3 rounds", "1 minute", "8 hours"))


@S.case("own", "an own number of the spell and a number typed for this cast win, in the overload too, and nothing is left over", ((1, 0, 2), (1, 0, 2)))
def _():
    a, b = cast(hero(actions=2)).state, cast(hero(), actions=2).state
    return tuple((actions_current(x), len(x.casting), x.overload) for x in (a, b))


@S.case("over", "a second cast of one round breaks the first one off, and it is said", ("Summon Monster I", 4))
def _():
    ch = dispatch(cast(hero()).state, "restore_actions").state
    r = cast(ch)
    said = [w for w in r.info.get("warnings", ()) if w[0] == "cast_broken"]
    return said[0][1], actions_current(r.state) + r.state.casting["left"] + 3


@S.case("saved", "an unfinished cast is saved and goes on after loading", (True, 2))
def _():
    ch = cast(hero(), calls=CALLS).state
    back = cio.loads(cio.dumps(ch))
    return back.casting == ch.casting, len(dispatch(back, "tick").state.creatures)


if __name__ == "__main__":
    sys.exit(S.run())
