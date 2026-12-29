"""Package 95.4: the morale of the hero and its own pain on a creature (RULES/summons.md "Morale and pain"); expected numbers by hand: bite +4, damage
+1, Fort +3, AC 15, CMD 14, CMB 2; scale 4 = +2 in combat; pain 3 = -3. ASCII only. Run: python Wp_claude/tests/model/test_p95_mind.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from _runner import Suite  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import summons as sm  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p95_mind")
WOLF = {"name": "Wolf", "hp_max": "13", "ac": "15", "cmd": "14", "cmb": "2", "saves": {"fort": "3"}, "skills": [{"name": "Hide", "bonus": "5"}],
        "attacks": [{"name": "Bite", "bonus": "4", "damage": "1d6"}],
        "abilities": [{"id": "a", "name": "A", "effects": [{"target": "damage", "value": 1}]}]}


def hero(fight=True, scale=4):
    ch = dispatch(replace(Character(), morale_scale=scale), "create_creature", fields=WOLF).state
    return replace(ch, in_combat=fight)


def mind(ch, **ticks):
    return dispatch(ch, "set_creature_mind", cid="cr1", **ticks).state


def three(ch):
    n = sm.numbers(ch, ch.creatures[0])
    a = n["attacks"][0]
    return a["bonus"], a["damage_more"], n["saves"]["fort"]


@S.case("off", "both ticks are off at first: nothing changes, whatever the hero has", (4, 1, 3))
def _():
    return three(hero())


@S.case("morale", "the morale of the hero: +2 in combat, nothing outside", ((6, 3, 5), (4, 1, 3)))
def _():
    return three(mind(hero(), morale=True)), three(mind(hero(False), morale=True))


@S.case("pain", "its own pain 3 without the tick does nothing; with both ticks 3 / 0 / 2; out of combat 1 / -2 / 0", ((4, 1, 3), (3, 0, 2), (1, -2, 0)))
def _():
    ch = dispatch(hero(), "set_creature_pain", cid="cr1", value=3).state
    both = mind(ch, morale=True, pain=True)
    return three(ch), three(both), three(replace(both, in_combat=False))


@S.case("not", "AC, CMD stay; CMB and the skills are rolls", (15, 14, -1, 2))
def _():
    ch = mind(dispatch(hero(), "set_creature_pain", cid="cr1", value=3).state, pain=True)
    n = sm.numbers(ch, ch.creatures[0])
    return n["ac_cells"]["1"], n["cmd"], n["cmb"], dict(n["skills"])["Hide"]


@S.case("kept", "saved with the character; editing the card keeps them; below 0 is refused", ((True, True, 3), (True, True, 3), "out_of_range"))
def _():
    ch = mind(dispatch(hero(), "set_creature_pain", cid="cr1", value=3).state, morale=True, pain=True)
    said = lambda c: (c.morale_on, c.pain_on, c.pain)      # noqa: E731
    back = cio.loads(cio.dumps(ch)).creatures[0]
    edited = dispatch(ch, "edit_creature", cid="cr1", fields={"notes": "x"}).state.creatures[0]
    try:
        dispatch(ch, "set_creature_pain", cid="cr1", value=-1)
        why = ""
    except CommandError as e:
        why = e.reason
    return said(back), said(edited), why


if __name__ == "__main__":
    sys.exit(S.run())
