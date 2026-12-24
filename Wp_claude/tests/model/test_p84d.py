"""Package 84 parts 0.7 and 0.8 (RULES/buffs.md "A status for N attacks", combat.md "Free attack"). Hand counted: the
step of the series is -5. Attack 0; the dragon gives x3; attack 0 (x2); new round (x2); attack 0 (x1); attack 0 (gone);
attack 0 (the series of this round had not begun); attack -5. The dragon gives +2 to hit too: not multiplied by 3.
Run: python Wp_claude/tests/model/test_p84d.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.maneuver_records import Maneuver, Special  # noqa: E402

S = Suite("test_p84d")
TMP = tempfile.mkdtemp(prefix="wp_p84d_")
STYLE = "unarmed_combat"
GIVE = {"id": "own", "name": "Dragon", "duration": "infinite", "attacks": 3,
        "effects": [{"target": "no_iterative", "value": 1}, {"target": "attack", "value": 2}]}


def hero(tag, give=GIVE, group=STYLE):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    dragon = Maneuver("dragon", "Dragon", required_group=group, cost_actions=0,
                      special=Special(roll="none", with_what="unarmed", no_advance=True, give_status=dict(give)))
    s.character = replace(s.character, maneuvers=s.character.maneuvers + (dragon,))
    assert s.dispatch("start_combat").ok
    return s


def fist(s):
    return rec.visible(s.character)[-1]


def press(s):
    r = s.dispatch("use_attack", rid=fist(s).rid)
    assert r.ok, r.reason
    return r.info["iterative"]


def dragon(s):
    r = s.dispatch("use_maneuver", mid="dragon")
    assert r.ok, r.reason


def shown(s):
    st = next((x for x in s.character.statuses if x.name == "Dragon" and x.active), None)
    return "gone" if st is None else ef.shown_name(st)[len("Dragon"):].strip()


@S.case("series", "0; x3; 0 x2; new round x2; 0 x1; 0 gone; 0; -5",
        [(0,), "\u00d73", (0, "\u00d72"), "\u00d72", (0, "\u00d71"), (0, "gone"), (0,), (-5,)])
def _():
    s = hero("series")
    seen = [(press(s),)]
    dragon(s)
    seen.append(shown(s))
    seen.append((press(s), shown(s)))
    assert s.dispatch("tick").ok
    seen.append(shown(s))
    seen.append((press(s), shown(s)))
    seen.append((press(s), shown(s)))
    seen.append((press(s),))
    seen.append((press(s),))
    return seen


@S.case("numbers", "+2 to hit is +2 with x3 left, not +6; the free attack has neither and takes nothing",
        (2, 0, "\u00d73"))
def _():
    s = hero("numbers")
    plain = av.attack(s.character, fist(s)).to_hit
    dragon(s)
    with_it = av.attack(s.character, fist(s)).to_hit
    rid = fist(s).rid
    free = ar.free_row(s, rid)["to_hit"]
    assert s.dispatch("free_attack", rid=rid).ok
    return with_it - plain, free - plain, shown(s)


@S.case("outside", "a weapon outside the style: the usual -5, no +2, the number stays; any: it counts",
        ((-5, 0, "\u00d73"), (0, "\u00d72")))
def _():
    s = hero("outside", group="knives")
    press_first = press(s)
    dragon(s)
    plain = s.character
    assert press_first == 0
    bonus = av.attack(plain, fist(s)).to_hit - av.attack(replace(plain, statuses=()), fist(s)).to_hit
    a = (press(s), bonus, shown(s))
    s2 = hero("any", give=dict(GIVE, attack_scope="any"), group="knives")
    press(s2)
    dragon(s2)
    return a, (press(s2), shown(s2))


@S.case("one_press", "a technique of 2 actions striking twice takes 1 and moves the series by 1", (1, 2))
def _():
    s = hero("one", give=dict(GIVE, effects=[]))
    twice = Maneuver("twice", "Twice", cost_actions=2, special=Special(with_what="unarmed", strikes=2))
    s.character = replace(s.character, maneuvers=s.character.maneuvers + (twice,))
    dragon(s)
    r = s.dispatch("use_maneuver", mid="twice")
    assert r.ok, r.reason
    st = next(x for x in s.character.statuses if x.name == "Dragon")
    return s.character.iterative_count, st.attacks - st.attacks_used


@S.case("by_hand_and_end", "by hand: 5 left, 0 ends it; the end of combat takes it; 'only this round' goes with it",
        ("\u00d75", "gone", "gone", "gone", "\u00d73"))
def _():
    s = hero("hand")
    dragon(s)
    st = next(x for x in s.character.statuses if x.name == "Dragon")
    assert s.dispatch("set_status_attacks", sid=st.sid, left=5).ok
    five = shown(s)
    assert s.dispatch("set_status_attacks", sid=st.sid, left=0).ok
    zero = shown(s)
    dragon(s)
    assert s.dispatch("end_combat").ok
    over = shown(s)
    s = hero("round", give=dict(GIVE, this_round=True))
    dragon(s)
    assert s.dispatch("tick").ok
    round_gone = shown(s)
    dragon(s)
    return five, zero, over, round_gone, shown(s)


if __name__ == "__main__":
    sys.exit(S.run())
