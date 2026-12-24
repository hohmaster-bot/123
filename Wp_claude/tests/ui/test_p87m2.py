"""Package 87A2 D1 through the window: the list beside "Movement". Each way: its actions, a movement or not, the status until
the next round; the words with "+1 movement"; the same ways as cells of the panel, a wheel or a key.
Hero: Dex 14 (+2), 3 actions, +3 dodge by a status. Run: python Wp_claude/tests/ui/test_p87m2.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model import moving as mv  # noqa: E402
from wp.ui import moving_menu  # noqa: E402
from test_p79be import strong  # noqa: E402

S = Suite("test_p87m2")


def hero(tag, fight=True):
    s, w = strong(tag)
    dodge = Status("Quick feet", sid="feet", effects=(Effect("ac", 3, "dodge"),))
    s.character = replace(s.character, statuses=s.character.statuses + (dodge,))
    if fight:
        assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    return s, w, w.blocks["combat"]


def left(s):
    return s.view("combat")["actions"]["current"] if isinstance(s.view("combat").get("actions"), dict) else sum(
        1 for _n, spent in s.view("combat")["action_squares"] if not spent)


def ac(s):
    return s.view("defense")["modes"]["front"]


def on(s):
    return [x.source for x in s.character.statuses if x.active and x.source.startswith(mv.SOURCE)]


@S.case("list", "the nine ways with their price in actions and whether they are a movement, then three that are only words",
        ({"move": (1, 1), "step": (1, 0), "step_out": (1, 1), "stand": (1, 1), "crawl": (1, 1), "mount": (1, 1),
          "charge": (2, 1), "run": (3, 1), "withdraw": (3, 1)}, {"tumble": (0, 1), "vault": (0, 1), "tumble_reaction": (0, 1)}))
def _():
    s, _w, b = hero("list")
    got = {}
    for wid, act in b.open_moves().items():
        before, moves = left(s), s.character.moves_round
        act.trigger() if hasattr(act, "trigger") else act.click()
        got[wid] = (before - left(s), s.character.moves_round - moves)
        s.undo()
    ways = {w.id for w in mv.WAYS}
    return {k: v for k, v in got.items() if k in ways}, {k: v for k, v in got.items() if k not in ways}


@S.case("run", "Run: the +3 of dodge and the +2 of Dex are gone until the next round; pressed twice there is one status",
        (-5, ["move:run"], 0, []))
def _():
    s, _w, b = hero("run")
    was = ac(s)
    b.open_moves()["run"].trigger()
    s.dispatch("restore_actions")
    b.open_moves()["run"].trigger()
    lost, held = ac(s) - was, on(s)
    assert s.dispatch("tick").ok
    return lost, held, ac(s) - was, on(s)


@S.case("charge", "Charge puts its line on until the end of the round and changes no number; the log says the way",
        (["move:charge"], True, True, []))
def _():
    s, w, b = hero("charge")
    was = s.view("sources", number="attack_melee")["total"]
    b.open_moves()["charge"].trigger()
    held = on(s)
    note = next(x.note for x in s.character.statuses if x.source == "move:charge")
    same = s.view("sources", number="attack_melee")["total"] == was and "+2" in note
    from wp.app import fight_text
    said = w.tr("moving.charge") in fight_text.view(s, w.tr)[0]["what"]
    assert s.dispatch("tick").ok
    return held, same, said, on(s)


@S.case("ends", "a status that ends by a movement: a step leaves it, a step out of a threatened area takes it", (True, False))
def _():
    s, w, _b = hero("ends")
    st = Status("Aim", sid="aim", ends_on_move=True)
    s.character = replace(s.character, statuses=s.character.statuses + (st,))
    out = []
    for wid in ("step", "step_out"):
        moving_menu.press(s.dispatch, w.tr, wid)
        out.append(next(x for x in s.character.statuses if x.sid == "aim").active)
    return tuple(out)


@S.case("calm", "out of combat nothing is counted and no status hangs on", (0, []))
def _():
    s, _w, b = hero("calm", fight=False)
    b.open_moves()["run"].trigger()
    return s.character.moves_round, on(s)


@S.case("cell", "every way is a command a cell of the panel, a wheel and a key can hold", (True, 1, "Panel"))
def _():
    from types import SimpleNamespace
    from wp.ui import quick_run
    s, w, _b = hero("cell")
    ids = {r[0] for r in qc.choices(s, w.tr, qc.COMMAND)}
    host = SimpleNamespace(win=w, run=s.dispatch)
    panel = SimpleNamespace(session=s, host=host, tr=w.tr)
    quick_run.PRESS[qc.COMMAND](panel, 0, {"kind": qc.COMMAND, "id": "move_charge", "name": ""})
    return {"move_" + x.id for x in mv.WAYS if x.id != mv.PLAIN} | {"move"} <= ids, s.character.moves_round, "Panel"


if __name__ == "__main__":
    sys.exit(S.run())
