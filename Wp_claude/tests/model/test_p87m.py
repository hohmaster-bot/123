"""Package 87A M1-M5, M7: the movements of the round, the marks, the statuses that end by a movement, the conditions, the
new fields of a technique (RULES/combat.md "Movement", "Special attacks"). Numbers by hand: base iteration 0/-5/-10/-20,
own step -4: 0/-4/-8/-16. Run: python Wp_claude/tests/model/test_p87m.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands import CommandError, dispatch  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.model import formula_vars as fv  # noqa: E402
from wp.model import iterative as itv  # noqa: E402
from wp.core import magic as mg  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model.class_types import ClassActive  # noqa: E402
from wp.model.character import Character, Feat, Maneuver, Special, Spell  # noqa: E402

S = Suite("test_p87m")
FIST = rec.default_unarmed().rid


def run(ch, *steps):
    for name, params in steps:
        ch = dispatch(ch, name, **params).state
    return ch


def hero(*maneuvers, **changes):
    return run(replace(Character(), maneuvers=tuple(maneuvers), **changes), ("start_combat", {}))


def tech(mid="t", moves=False, **special):
    return Maneuver(mid, mid.upper(), moves=moves, special=Special(with_what="any", **special))


def use(ch, mid="t", **more):
    return dispatch(ch, "use_maneuver", mid=mid, **more)


def hit(ch, mid="t"):
    m = next(x for x in ch.maneuvers if x.mid == mid)
    return mv.view_one(ch, m).weapons[0].to_hit


@S.case("count", "two movements: 2 and one action each; a new round 0 and 2; the end of the combat 0 and 0",
        ((2, 0, 1), (0, 2), (0, 0)))
def _():
    from wp.commands.action_cmds import actions_current
    ch = run(hero(), ("move", {}), ("move", {}))
    first = (ch.moves_round, ch.moves_last_round, actions_current(ch))
    ch = run(ch, ("tick", {}))
    second = (ch.moves_round, ch.moves_last_round)
    ch = run(ch, ("move", {}), ("end_combat", {}))
    return first, second, (ch.moves_round, ch.moves_last_round)


@S.case("short", "no actions left: the movement counts, the counter of the actions stays 0 and the press says so",
        (1, 0, (("actions_short", 1, 0),)))
def _():
    ch = replace(hero(), actions_current=0)
    r = dispatch(ch, "move")
    return r.state.moves_round, r.state.actions_current, r.info["warnings"]


@S.case("peace", "out of combat nothing is counted; the hand correction is refused there, in combat it sets the number",
        (0, "no_combat_active", 3, "out_of_range"))
def _():
    quiet = run(Character(), ("move", {}))
    out = [quiet.moves_round]
    for ch, n in ((Character(), 1), (hero(), 3), (hero(), -1)):
        try:
            out.append(dispatch(ch, "set_moves", n=n).state.moves_round)
        except CommandError as e:
            out.append(e.reason)
    return tuple(out)


@S.case("marks", "a technique, an ability with a button, a spell with the mark: one press = one movement",
        (1, 1, 1, 0))
def _():
    a = use(hero(tech(moves=True))).state.moves_round
    f = Feat("f", "F", moves=True, actives=(ClassActive("x", "X"),))
    b = dispatch(hero(feats=(f,)), "use_active", fid="f", aid="x").state.moves_round
    ch = hero(spells=(Spell("s", "S", circle=1, moves=True), Spell("q", "Q", circle=1)), class_id="", caster=mg.MAGE)
    ch = replace(ch, mana=replace(ch.mana, current=50, max=50), level=5)
    c = dispatch(ch, "cast_spell", spid="s").state.moves_round
    return a, b, c, dispatch(ch, "cast_spell", spid="q").state.moves_round


@S.case("itself", "the movement inside a technique is not for itself, only for the next press: +4 with moved_ge:1",
        (0, 4))
def _():
    m = replace(tech(moves=True, no_iterative=True), effects=(Effect("attack", 4, condition="moved_ge:1"),))
    ch = hero(m)
    first = hit(ch)
    return first, hit(use(ch).state)


@S.case("ends", "a status that ends by a movement: by the button, by a marked technique, never by a plain one; the one the "
                "technique itself gives stays", (False, False, True, True))
def _():
    st = Status("Mark", sid="m", ends_on_move=True)
    on = lambda ch: next(s.active for s in ch.statuses if s.name == "Mark")
    gives = tech("g", True, give_status={"name": "Mark", "ends_on_move": True})
    a = on(run(hero(statuses=(st,)), ("move", {})))
    b = on(use(hero(tech(moves=True), statuses=(st,))).state)
    c = on(use(hero(tech(), statuses=(st,))).state)
    return a, b, c, on(use(hero(gives), "g").state)


@S.case("conditions", "moved_ge:2 after two movements; still = none in this and the last round",
        ((False, True), (True, False, False, True)))
def _():
    ch = hero()
    one = run(ch, ("move", {}))
    two = run(one, ("move", {}))
    later = run(two, ("tick", {}))
    return (fv.condition(one, "moved_ge:2"), fv.condition(two, "moved_ge:2")), \
        tuple(fv.condition(x, "still") for x in (ch, one, later, run(later, ("tick", {}))))


@S.case("own-step", "a technique with the step -4 as 1st, 2nd, 3rd, 4th attack: 0/-4/-8/-16; the ordinary attack after it -5",
        ((0, -4, -8, -16), -5))
def _():
    ch, out = hero(tech(iterative_step=-4)), []
    for n in range(4):
        out.append(hit(replace(ch, iterative_count=n)))
    after = use(ch).state
    return tuple(out), itv.penalty(after, None)


@S.case("limit", "a status for one attack \"at most -2\": -10 becomes -2, once", (-10, -2, 0, -20))
def _():
    ch = replace(hero(), iterative_count=2)
    lim = Status("L", sid="l", attacks=1, iterative_limit=2)
    with_it = replace(ch, statuses=(lim,))
    after = run(with_it, ("use_attack", {"rid": FIST}))
    return itv.penalty(ch), itv.penalty(with_it), int(after.statuses[0].active), itv.penalty(after)


@S.case("first-free", "the first press of the round is no attack of the series: 0 and the count stands; the second counts; a "
                      "new round again; only with its weapon kind", ((0, 1), (-5, 2), 0, -5))
def _():
    ch = replace(hero(tech(first_free=True)), iterative_count=1)
    first = hit(ch)
    a = use(ch).state
    b = use(a).state
    again = hit(replace(run(b, ("tick", {})), iterative_count=1))
    other = replace(hero(tech(first_free=True, first_free_kinds=("knife",))), iterative_count=1)
    return (first, a.iterative_count), (hit(a), b.iterative_count), again, hit(other)


@S.case("per-use", "+2 to hit with each use in the round: +2, +4, +6; a new round: +2", (2, 4, 6, 2))
def _():
    ch, out = hero(tech(per_use_hit=2, no_iterative=True)), []
    for _n in range(3):
        out.append(hit(ch))
        ch = use(ch).state
    return tuple(out) + (hit(run(ch, ("tick", {}))),)


@S.case("targets", "3 targets: one press, one attack of the series, one action; the answer is remembered; 11 is refused",
        ((3, 1, 1), "out_of_range"))
def _():
    ch = hero(tech(targets=True))
    r = use(ch, targets=3)
    try:
        use(ch, targets=11)
        why = ""
    except CommandError as e:
        why = e.reason
    return (r.state.target_counts["t"], r.state.iterative_count, r.info["actions"]), why


if __name__ == "__main__":
    sys.exit(S.run())
