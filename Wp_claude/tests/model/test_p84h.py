"""Package 84 part L (RULES/combat.md "Combat log and undo"): one line of the combat log cancelled by itself, put back,
rolled back to. The scene of the package: the dragon (action -1, balance -10, x3), an attack (action -1, x2), damage 12;
by resources.md HP lose the whole damage (20 -> 8) and the balance what it has (8 -> 0), not "HP -4" (Q557). Cancel
ONLY the attack: actions +1, x3, the damage stays.
Run: python Wp_claude/tests/model/test_p84h.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app import fight_text as ft  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands import action_cmds as act  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.maneuver_records import Maneuver, Special  # noqa: E402

S = Suite("test_p84h")
TMP = tempfile.mkdtemp(prefix="wp_p84h_")
GIVE = {"id": "own", "name": "Dragon", "duration": "infinite", "attacks": 3,
        "effects": [{"target": "no_iterative", "value": 1}]}


def tr(key, **params):
    return i18n.t(key, "en", **params)


def hero(tag, **sheet):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    dragon = Maneuver("dragon", "Dragon", required_group="unarmed_combat", cost_balance=10, actions=1,
                      special=Special(roll="none", with_what="unarmed", no_advance=True, give_status=dict(GIVE)))
    balance = sheet.pop("balance_current", 0)
    s.character = replace(s.character, maneuvers=s.character.maneuvers + (dragon,), balance_bonus=18, **sheet)
    assert s.dispatch("start_combat").ok
    s.character = replace(s.character, balance_current=balance)
    return s


def run(s, command, **params):
    r = s.dispatch(command, **params)
    assert r.ok, (command, r.reason, r.params)
    return r


def attack(s):
    run(s, "use_attack", rid=rec.visible(s.character)[-1].rid)


def numbers(s):
    ch = s.character
    st = next((x for x in ch.statuses if x.name == "Dragon" and x.active), None)
    return (act.actions_current(ch), ch.balance_current, ch.hp_current,
            "" if st is None else ef.mark_of(st).strip(), ch.iterative_count)


def bare(ch):
    return replace(ch, log=(), log_seq=0)


def lines(s):
    return s.fight_lines()


def cancel(s, i):
    r = s.fight_turn_line(lines(s)[i].lid)
    assert r.ok, r.reason


def three(tag):
    s = hero(tag, balance_current=18, hp_rolls=(20,), hit_die=20, hp_current=20)
    run(s, "use_maneuver", mid="dragon")
    attack(s)
    run(s, "take_hit", rows=((12, "physical"),))
    return s


@S.case("only-attack", "dragon, attack, damage 12; cancel ONLY the attack: actions +1, x3, the damage stays; put back "
        "as before", [(2, 8, 20, "\u00d73", 0), (1, 8, 20, "\u00d72", 0), (1, 0, 8, "\u00d72", 0),
                      (2, 0, 8, "\u00d73", 0), (1, 0, 8, "\u00d72", 0), True])
def _():
    s = hero("only", balance_current=18, hp_rolls=(20,), hit_die=20, hp_current=20)
    seen = []
    run(s, "use_maneuver", mid="dragon")
    seen.append(numbers(s))
    attack(s)
    seen.append(numbers(s))
    run(s, "take_hit", rows=((12, "physical"),))
    seen.append(numbers(s))
    before = bare(s.character)
    cancel(s, 1)
    seen.append(numbers(s))
    assert s.fight_turn_line(lines(s)[1].lid, cancel=False).ok
    seen.append(numbers(s))
    seen.append(bare(s.character) == before)
    return seen


@S.case("dragon", "cancel the dragon: the status goes, balance +10, the attack and the damage stay", (2, 10, 8, "", 0))
def _():
    s = three("dragon")
    cancel(s, 0)
    return numbers(s)


@S.case("layers", "damage 6 with 4 temporary HP, heal 1, cancel the damage: 4 temp back, HP +2, not over the maximum",
        [(0, 6), (0, 7), (4, 8)])
def _():
    s = hero("layers", balance_current=0, hp_rolls=(8,), hp_current=8, temp_hp=4)
    run(s, "take_hit", rows=((6, "physical"),))
    seen = [(s.character.temp_hp, s.character.hp_current)]
    run(s, "restore", resource="hp", amount=1)
    seen.append((s.character.temp_hp, s.character.hp_current))
    cancel(s, 0)
    seen.append((s.character.temp_hp, s.character.hp_current))
    return seen


@S.case("old-round", "a press of round 1 cancelled in round 2: the balance back (not over the "
        "maximum 18: it was 9), the action and the series not", ((2, 9, 0), ("the action does not come back: the round is over",), True))
def _():
    s = hero("old", balance_current=18)
    run(s, "use_maneuver", mid="dragon")
    run(s, "tick")
    attack(s)
    lid = lines(s)[0].lid
    row = next(r for r in ft.view(s, tr) if r["lid"] == lid)
    bal = s.character.balance_current
    cancel(s, 0)
    ch = s.character
    return (act.actions_current(ch), ch.balance_current - bal, ch.iterative_count), row["lost"], ch.combat_round == 2


def tick_scene(tag):
    s = hero(tag, balance_current=5, balance_regen_bonus=2, hp_rolls=(20,), hit_die=20, hp_current=15)
    run(s, "spend_actions", n=2)
    run(s, "apply_status", entry={"name": "One", "effects": [], "per_tick_hp": 3}, ticks=1)
    run(s, "apply_status", entry={"name": "Five", "effects": [], "per_tick_hp": -2}, ticks=5)
    return s


@S.case("tick", "zero initiative by accident with statuses of 1 and 5 rounds, damage by rounds and regeneration: "
        "cancelled at once = the character before it, the old round", (True, 1, True))
def _():
    s = tick_scene("tick")
    before = bare(s.character)
    run(s, "tick")
    changed = bare(s.character) != before
    cancel(s, len(lines(s)) - 1)
    return changed, s.character.combat_round, bare(s.character) == before


@S.case("tick-attack", "the same after one attack in the new round: all back, the attack stays",
        (1, True, True, True, 1, 0))
def _():
    s = tick_scene("tickatk")
    before = s.character
    run(s, "tick")
    tick = lines(s)[-1].lid
    attack(s)
    assert s.fight_turn_line(tick).ok
    ch = s.character
    one = lambda c: sorted((x.name, x.remaining, x.active) for x in c.statuses)
    return (ch.combat_round, one(ch) == one(before), ch.hp_current == before.hp_current,
            ch.balance_current == before.balance_current, ch.iterative_count, act.actions_current(ch))


@S.case("end", "the end of the fight cancelled; undo takes the cancel back; roll back to a line",
        (True, False, True, (True, True, True), True))
def _():
    s = three("end")
    run(s, "end_combat")
    cancel(s, len(lines(s)) - 1)
    back = s.character.in_combat
    s.undo()
    undone = s.character.in_combat
    s.redo()
    again = s.character.in_combat
    start = bare(lines(s)[0].before)
    assert s.fight_rollback(lines(s)[0].lid).ok
    return back, undone, again, tuple(x.cancelled for x in lines(s)[:3]), bare(s.character) == start


@S.case("reset", "kept for the whole fight whatever the undo depth says; a new fight starts it empty", (7, 0))
def _():
    s = hero("reset", balance_current=0)
    s.settings("set_setting", key="undo_depth", value=2)
    for _i in range(7):
        run(s, "restore_actions") if _i % 2 else run(s, "spend_actions", n=1)
    n = len(lines(s))
    run(s, "end_combat")
    run(s, "start_combat")
    return n, len(lines(s))


@S.case("words", "a row names what was done and what it changed", ("action \u22121", "balance \u221210",
                                                                    "+ Dragon \u00d73"))
def _():
    s = hero("words", balance_current=18)
    run(s, "use_maneuver", mid="dragon")
    return ft.view(s, tr)[0]["changes"][:3]


if __name__ == "__main__":
    sys.exit(S.run())
