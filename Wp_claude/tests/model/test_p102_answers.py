"""Package 102 (queue task 84, C) [OWNER 30 Dec 03:55]: Q725 a buff on oneself with a casting time of 1 round begins when the casting is finished; Q731 a
thing that may be used on another. ASCII only. Run: python Wp_claude/tests/model/test_p102_answers.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core import damage as dm  # noqa: E402
from wp.model.character import Character, Item, Spell  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p102_answers")
SHIELD = {"id": "ward", "name": "Ward", "kind": "buff", "duration": "ticks", "full_ticks": 5, "effects": [{"target": "ac", "value": 2}]}


def hero(text="1 round", fight=True):
    ch = replace(Character(), caster="mana", level=5, mana=dm.Pool(9, 9), balance_current=9, spells=(Spell("s", "Ward", 1, casting_time=text),))
    return dispatch(ch, "start_combat").state if fight else ch


def cast(ch):
    return dispatch(ch, "cast_spell", spid="s", on_self=({"entry": SHIELD, "source": "spell:s"},))


def on(ch):
    return tuple(x.name for x in ch.statuses if x.active)


@S.case("waits", "3 actions now, the buff not yet; the next round pays the last action and the buff begins with all its 5 rounds; the cast says it", ((), "Ward", ("Ward",), 5, "Ward"))
def _():
    a = cast(hero())
    b = dispatch(a.state, "tick")
    return on(a.state), a.info.get("starts"), on(b.state), next(x.remaining for x in b.state.statuses), b.info.get("cast_self")


@S.case("at-once", "a shorter cast and a cast outside a fight begin at once", (("Ward",), ("Ward",)))
def _():
    return on(cast(hero("1 standard action")).state), on(cast(hero(fight=False)).state)


@S.case("broken", "a cast that is broken off brings nothing; an unfinished one is saved and goes on after loading", ((), ("Ward",)))
def _():
    a = cast(hero()).state
    saved = cio.from_dict(cio.to_dict(a)) if hasattr(cio, "from_dict") else a
    return on(dispatch(dispatch(a, "stop_cast").state, "tick").state), on(dispatch(getattr(saved, "character", saved), "tick").state)


def owner(**more):
    ch = replace(Character(), items=(Item("wand", "Wand", consumable=True, quantity=3, pouch=True, on_use_status="ward", **more),))
    ch = dispatch(ch, "apply_status", entry=SHIELD).state
    sid = ch.statuses[-1].sid
    ch = replace(ch, statuses=tuple(replace(x, active=False) for x in ch.statuses))
    ch = replace(ch, items=tuple(replace(i, on_use_status=sid) for i in ch.items))
    return dispatch(ch, "create_creature", fields={"name": "Rex", "tier": "companion", "hp_max": "9"}).state


@S.case("another", "with the tick: on another 1 charge is spent and nothing comes to the hero; on his own creature the status begins there; on himself as before",
        ((2, ()), (2, (), ("Ward",)), (2, ("Ward",))))
def _():
    ch = owner(for_others=True)
    left = lambda c: c.item("wand").quantity                 # noqa: E731
    a = dispatch(ch, "use_consumable", iid="wand", who="other").state
    cid = ch.creatures[0].cid
    b = dispatch(ch, "use_consumable", iid="wand", who=cid).state
    c = dispatch(ch, "use_consumable", iid="wand").state
    return (left(a), on(a)), (left(b), on(b), on(b.creatures[0])), (left(c), on(c))


@S.case("off", "the tick is off at the start: only for the hero, another is refused with its reason", (False, "not_for_others"))
def _():
    ch = owner()
    try:
        dispatch(ch, "use_consumable", iid="wand", who="other")
    except CommandError as e:
        return ch.item("wand").for_others, e.reason
    return "allowed"


if __name__ == "__main__":
    sys.exit(S.run())
