"""Package 95 point 6: the summoning spells of circle 1. Wizard 6: a called creature stays 6 rounds; Mount 2 hours a level = 12 hours, until it
is switched off. Dog: HP 6, AC 13, bite +2 1d4+1. ASCII only. Run: python Wp_claude/tests/ui/test_p95_call.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import creature_view as cv  # noqa: E402
from wp.app import ui_data  # noqa: E402

import test_p95_cast as base  # noqa: E402

S = Suite("test_p95_call")
SPELLS = {"summon_monster_i": 8, "summon_nature_s_ally_i": 11, "summon_minor_monster": 7, "summon_minor_ally": 7, "mount": 2}


def wizard(eid):
    s, w, p = base.wizard(beasts=0)
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", eid)).ok
    w.character_changed()
    nsk.settle(2)
    return s, w, p, next(x for x in s.character.spells if x.source == "catalog:" + eid)


@S.case("lists", "every spell calls only its own creatures; a bound animal is never one of them", (SPELLS, 0))
def _():
    s = base.wizard(beasts=0)[0]
    got = {}
    for eid in SPELLS:
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", eid)).ok
        got[eid] = len(cv.called(s, next(x for x in s.character.spells if x.source == "catalog:" + eid)))
    return got, sum(1 for e, _src in cv.templates(s, called=False) if e.get("called_by"))


@S.case("dog", "'Cast' opens the card, nothing is paid yet; the dog: mana 1, one line, 6 rounds; one undo takes all back", (0, 0, 1, 1, ("\u0421\u043e\u0431\u0430\u043a\u0430", 6, 6), (0, 24)))
def _():
    s, w, p, sp = wizard("summon_monster_i")
    n = len(s.fight_lines())
    p.rows_of[sp.spid]["cast"].click()
    nsk.settle(1)
    free = 24 - s.character.mana.current, len(s.character.creatures)
    w.card.buttons["creature:sm_dog"].click()
    w.card.buttons["go"].click()
    nsk.settle(2)
    c = s.character.creatures[0]
    got = free + (24 - s.character.mana.current, len(s.fight_lines()) - n, (c.name, c.rounds_left, c.hp_current))
    s.undo()
    return got + ((len(s.character.creatures), s.character.mana.current),)


@S.case("1d3", "how many is typed by the player: nothing and 4 are refused in words, 2 come at once", (0, 0, 2))
def _():
    s, w, p, sp = wizard("summon_minor_monster")
    p.rows_of[sp.spid]["cast"].click()
    out = []
    for text in ("", "4", "2"):
        w.card.fields["count"].setText(text)
        w.card.buttons["go"].click()
        out.append(len(s.character.creatures))
    return tuple(out)


@S.case("mount", "Mount: 2 hours a level = no rounds that run out", (0, True))
def _():
    s, w, p, sp = wizard("mount")
    p.rows_of[sp.spid]["cast"].click()
    said = any("12" in t for t in w.card.notes)
    w.card.buttons["go"].click()
    return s.character.creatures[0].rounds_left, said


@S.case("cell", "the same card from a cell of the quick panel: one way of casting", True)
def _():
    from wp.ui import roll_copy as rc
    from wp.ui import run_action
    s, w, _p, sp = wizard("summon_monster_i")
    w.card = None
    run_action.cast(w, s, w.tr, rc._run(w), spid=sp.spid, both=True)
    return w.card is not None and "go" in w.card.buttons


if __name__ == "__main__":
    sys.exit(S.run())
