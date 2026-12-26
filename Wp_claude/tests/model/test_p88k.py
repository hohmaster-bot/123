"""Package 88 part B: the class Skaut (Godbound): the pace spent and gained, the die of the pressing, the boiling blood, the instincts,
the haste, a combat of 4 rounds written out by hand.
Run: python Wp_claude/tests/model/test_p88k.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import strikes as st  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import body_view as bv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import races  # noqa: E402

S = Suite("test_p88k")
TMP = tempfile.mkdtemp(prefix="wp_p88k_")
tr = lambda key, **kw: i18n.t(key, "ru", **kw)
KIT = {e["id"]: e for e in store.load_shipped("class_abilities").entries if e.get("class") == "skaut"}
PACE, PRESS, BLOOD, HASTE = "skaut_pace", "skaut_pressing", "skaut_blood", "skaut_haste"
N = [0]


def hero(level=1, pace=0, *more, fight=True):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "characters"), os.path.join(TMP, str(N[0]), "settings"))
    s.new("Actor")
    ch = replace(s.character, level=level, hp_rolls=(20,) * level, hp_current=20 * level, balance_bonus=20, balance_current=20, base_speed=30)
    for aid in (PACE, PRESS) + ((BLOOD,) if level > 1 else ()) + ((HASTE,) if level > 2 else ()) + more:
        ch = races.take_ability(ch, "", KIT[aid], source="class:skaut")
    s.character = replace(ch, pools=tuple(replace(p, current=pace) for p in ch.pools))
    if fight:
        assert s.dispatch("start_combat").ok
    return s


def pace(s):
    return s.character.pools[0].current


def do(s, name, **params):
    r = s.dispatch(name, **params)
    assert r.ok, (name, r.reason, r.params)
    return r


def press(s, aid, fid=PACE):
    return s.dispatch("use_active", fid=fid, aid=aid)


def die(s):
    """(the dice of the pressing, may it be used)."""
    from wp.model import strike as stk
    x = next(s_ for s_ in stk.switches(s.character) if s_.sid == PRESS)
    from wp.model import formula_vars as fv
    return st.add_text(x), fv.condition(s.character, x.strike["condition"])


@S.case("die", "pace 2, 4, 6, movements 0..4: 1d4 1d6 1d8 1d12 1d12; 2 dice from 4, 3 from 6; pace 1 = grey", (
    ["1d4", "1d6", "1d8", "1d12", "1d12"], "2d4", "3d4", False))
def _():
    s, out = hero(5, 2), []
    for n in range(5):
        s.character = replace(s.character, moves_round=n)
        out.append(die(s)[0])
    return out, die(hero(5, 4))[0], die(hero(5, 6))[0], die(hero(5, 1))[1]


@S.case("dash", "Ryvok x3: speed 30 + 15, athletics +6; speed 10: at most +10; it ends with the round; pace 3 -> 0, the 4th refused", (
    45, 6, 20, 30, 0, "not_enough_need_have"))
def _():
    s, slow = hero(4, 3), hero(4, 3)
    slow.character = replace(slow.character, base_speed=10)
    for _n in range(3):
        assert press(s, "dash").ok and press(slow, "dash").ok
    fast = bv.speed(s.character)
    from wp.core import bonuses as bo
    from wp.model import derived_view as dvw
    ath = dvw.total(s.character, bo.SKILL, skill="athletics")
    left, fourth = pace(s), press(s, "dash").reason
    do(s, "tick")
    return fast, ath, bv.speed(slow.character), bv.speed(s.character), left, fourth


@S.case("saves", "Impulse x2 fort +2, Reaction ref +1, Adaptation will +1 and attack +1", (2, 1, 1, 1))
def _():
    s = hero(4, 4)
    for a in ("impulse", "impulse", "reaction", "adapt"):
        assert press(s, a).ok
    from wp.model import derived_view as dvw
    t = lambda x: dvw.total(s.character, x)
    return t("save:fort"), t("save:ref"), t("save:will"), t("attack")


@S.case("through", "through the cell of an enemy: +1 once a round, again in the next one (a movement keeps the pace)", (1, "press_per_round", 3))
def _():
    s = hero(3)
    assert press(s, "through").ok
    one, no = pace(s), press(s, "through").reason
    do(s, "move")
    do(s, "tick")
    assert press(s, "through").ok
    return one, no, pace(s)


@S.case("after", "in the back / close to an ally / killed: +1 each, never above the maximum 2", [1, 2, 2])
def _():
    s, out = hero(1), []
    for a in ("back", "ally", "down"):
        do(s, "after_attack", where="feat:" + PACE, aid=a)
        out.append(pace(s))
    return out


@S.case("haste", "level 3: 4 of the pace, 3 actions -> 4, once a round; the next round has 3 again", (4, 0, "press_per_round", 3))
def _():
    s = hero(3, 4)
    assert press(s, "haste", HASTE).ok
    from wp.commands.action_cmds import actions_current as now
    have, left = now(s.character), pace(s)
    s.character = replace(s.character, pools=tuple(replace(p, current=4) for p in s.character.pools))
    no = press(s, "haste", HASTE).reason
    do(s, "tick")
    return have, left, no, now(s.character)


@S.case("hunt", "level 5: the maximum 6, half = 3; at 5 it stays 5", (3, 5))
def _():
    a, b = hero(5, 0, "skaut_inst_hunt"), hero(5, 5, "skaut_inst_hunt")
    assert press(a, "hunt", "skaut_inst_hunt").ok and press(b, "hunt", "skaut_inst_hunt").ok
    return pace(a), pace(b)


@S.case("reflexes", "Dex 18: flat-footed takes 4 and the whole dodge from the AC; with the instinct nothing", (True, True))
def _():
    from wp.catalog import convert
    e = next(x for x in store.load_shipped("statuses").entries if x["id"] == "flat_footed")
    out = []
    for more in ((), ("skaut_inst_reflexes",)):
        s = hero(2, 0, *more)
        s.character = replace(s.character, abilities=dict(s.character.abilities, dex=replace(s.character.abilities["dex"], base=18)))
        from wp.model import ac_zones_view as az
        before = az.rules(s.character).dex_loss_cells
        st_ = replace(convert.status_from_entry(e), active=True, full_ticks=3, remaining=3)
        s.character = replace(s.character, statuses=s.character.statuses + (st_,))
        out.append((len(before), az.rules(s.character).dex_loss_cells == before))
    return out[0][0] > 0 and not out[0][1], out[1][1]


@S.case("fight", "level 2 (max 3), written out by hand: pace, die, temporary HP, damage bonus after every press", [
    ("move", 1, "0"), ("move", 2, "1d8"), ("back", 3, "1d8"), ("hit into temporary HP", 2, "1d8"), ("undo", 3, "1d8"),
    ("tick, moved", 3, "1d4"), ("impulse", 2, "1d4"), ("tick, still: 2 + 2 = 4", 0, 4, 4), ("move", 1, "0"), ("tick", 1, 0, 0)])
def _():
    s, out = hero(2), []

    def note(word):
        out.append((word, pace(s), die(s)[0]))
    do(s, "move")
    note("move")
    do(s, "move")
    note("move")
    do(s, "after_attack", where="feat:" + PACE, aid="back")
    note("back")
    s.character = replace(s.character, temp_hp=5)
    do(s, "take_damage", amount=2)
    note("hit into temporary HP")
    s.undo()
    note("undo")
    s.character = replace(s.character, temp_hp=0)
    do(s, "tick")
    note("tick, moved")
    assert press(s, "impulse").ok
    note("impulse")

    def blood(word):
        b = next(x for x in s.character.statuses if x.sid == BLOOD)
        out.append((word, pace(s), dv.temp_hp_total(s.character), b.stacks if b.active else 0))
    do(s, "tick")
    blood("tick, still: 2 + 2 = 4")
    do(s, "move")
    note("move")
    do(s, "tick")
    blood("tick")
    return out


@S.case("still at level 1", "level 1, no movement: the pace goes and nothing comes", (0, 0))
def _():
    s = hero(1, 2)
    do(s, "tick")
    return pace(s), dv.temp_hp_total(s.character)


@S.case("other rules", "the statuses of a round do not outlive the combat", 0)
def _():
    s = hero(4, 4)
    assert press(s, "dash").ok and press(s, "adapt").ok
    do(s, "end_combat")
    return sum(x.active for x in s.character.statuses if isinstance(x, Status))


if __name__ == "__main__":
    sys.exit(S.run())
