"""Package 88 part A: extra damage of a class, a feat, an item (a switch of the damage with `addon`): the dice are formulas read at the
moment of the attack, grey with the reason in words, the outer circle of the wheel, "all together", free attacks, the switch and
the circle together counted once, the largest of a kind only, one line and one undo, the form of an own ability.
Run: python Wp_claude/tests/app/test_p88a.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import strike_wheel as sw  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import weapons_catalog as wc  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.core.resource_types import ResourcePool  # noqa: E402
from wp.i18n import i18n  # noqa: E402

S = Suite("test_p88a")
TMP = tempfile.mkdtemp(prefix="wp_p88a_")
tr = lambda key, **kw: i18n.t(key, "ru", **kw)
CAT = wc.load_default()
SCOUT = {"addon": True, "dice_count": "pool:pace / 2", "dice_size": "at(moves + 1, 4, 6, 8, 12)", "condition": "pool_ge:pace:2"}
WORD = "\u0434\u043e\u043f. \u0443\u0440\u043e\u043d"          # "extra damage"
N = [0]


def hero(pace=2, moves=0, strikes=(("scout", SCOUT),), active=()):
    N[0] += 1
    s = Session(os.path.join(TMP, str(N[0]), "characters"), os.path.join(TMP, str(N[0]), "settings"))
    s.new("Actor")
    assert s.dispatch("add_entry", collection="items", record=replace(wc.make_item(CAT, "club", "w"), carried=True)).ok
    assert s.dispatch("equip_hands", iid="w").ok
    assert s.dispatch("start_combat").ok
    s.character = replace(s.character, pools=(ResourcePool("pace", "Pace", 9, pace),), moves_round=moves, statuses=tuple(
        Status(name=sid.title(), sid=sid, active=sid in active, standing="yes", strike=d) for sid, d in strikes))
    return s


def rid_of(s):
    return sw.arms(s, tr)[0].rid


def attack(s):
    return st.of_row(tr, s, "attack", rid_of(s))


def ring(s):
    arm = sw.arms(s, tr)[0]
    return sw.cells(s, tr, arm)[0].boosts


@S.case("dice", "2-3 pace one die, 4-5 two, 6 three; 0 / 1 / 2 / 3 / 5 movements: d4 d6 d8 d12 d12",
        ["1d4", "1d6", "1d8", "1d12", "1d12", "2d4", "2d6", "3d8"])
def _():
    return [st.ticks(tr, s, attack(s))[0]["text"] for s in (hero(p, m) for p, m in (
        (2, 0), (3, 1), (2, 2), (2, 3), (3, 5), (4, 0), (5, 1), (6, 2)))]


@S.case("grey", "pace 1: the button says the word and whose it is, the reason has both numbers; the wheel shows it grey", (
    "\u0414\u043e\u043f. \u0443\u0440\u043e\u043d: Scout", "Pace 1, \u043d\u0443\u0436\u043d\u043e 2", "Pace 1, \u043d\u0443\u0436\u043d\u043e 2", ("scout",)))
def _():
    s = hero(1)
    row, b = st.ticks(tr, s, attack(s))[0], ring(s)[0]
    return row["label"], row["why"], b.why, b.sids


@S.case("grey does nothing", "thrown all the same: no dice of it", True)
def _():
    s = hero(1)
    return st.damage(tr, s, attack(s), ("scout",))[0] == st.damage(tr, s, attack(s))[0]


@S.case("text", "the dice are a part of the damage and named in it", (True, True, ("scout",)))
def _():
    s = hero(2, 1)
    text, sids = st.damage(tr, s, attack(s), ("scout",))
    return "+1d6" in text, WORD + " 1d6" in text, sids


@S.case("wheel", "one part, the damage alone; a character without add-ons has no outer ring", (((0, "hurt"),), "+1d8", ()))
def _():
    s = hero(2, 2)
    arm = sw.arms(s, tr)[0]
    cell = sw.cells(s, tr, arm)[0]
    return sw.ring_parts(cell), cell.boosts[0].text, ring(hero(strikes=()))


@S.case("once", "switched on: every throw has it once, also from the lit part of the circle", (1, 1, True, ()))
def _():
    s = hero(2, 1, active=("scout",))
    b = ring(s)[0]
    plain, both = st.damage(tr, s, attack(s))[0], st.damage(tr, s, attack(s), ("scout",))[0]
    return plain.count("+1d6"), both.count("+1d6"), b.on, b.sids


TWO = (("scout", SCOUT), ("beast", {"addon": True, "hit": 2, "flat": 2, "one_of": "enemy"}), ("dead", {"addon": True, "hit": 4, "flat": 4, "one_of": "enemy"}))


@S.case("all", "all together: the scout and the LARGEST enemy, never both enemies", ("*", ("scout", "dead"), "+1d4+4", True))
def _():
    s = hero(2, strikes=TWO)
    b = ring(s)[-1]
    text = st.damage(tr, s, attack(s), ("scout", "beast", "dead"))[0]
    return b.sid, b.sids, b.text, "+4+" in text.replace("1d4", "") or "+4" in text and "+2" not in text


@S.case("largest", "both enemies switched on: +4 to the attack, not +6", 4)
def _():
    base = attack(hero(strikes=()))
    s = hero(2, strikes=TWO, active=("beast", "dead"))
    return attack(s).hits[0].row["to_hit"] - base.hits[0].row["to_hit"]


@S.case("covered", "a status that gives the same is on: the part is lit and nothing is added", (True, 0))
def _():
    s = hero(2, strikes=(("dead", {"addon": True, "hit": 4, "flat": 4, "covered_by": "switch"}),))
    s.character = replace(s.character, statuses=s.character.statuses + (Status(name="On", sid="switch", active=True),))
    return ring(s)[0].on, len(st.damage(tr, s, attack(s), ("dead",))[1])


@S.case("free attacks", "by default they have it; with the tick off they do not", (1, 0))
def _():
    out = []
    for d in (SCOUT, dict(SCOUT, not_free=True)):
        s = hero(2, strikes=(("scout", d),))
        assert s.dispatch("free_attack", rid=rid_of(s)).ok
        out.append(len(st.ticks(tr, s, st.last(tr, s))))
    return tuple(out)


@S.case("own movement", "a movement after the attack does not change the die of that attack, the next one has it", ("1d4", "1d6"))
def _():
    s = hero(2)
    rid = rid_of(s)
    assert s.dispatch("use_attack", rid=rid).ok and s.dispatch("move").ok
    first = st.ticks(tr, s, st.last(tr, s))[0]["text"]
    assert s.dispatch("use_attack", rid=rid).ok
    return first, st.ticks(tr, s, st.last(tr, s))[0]["text"]


@S.case("own technique", "D1: a shot on the run: its own movement counts for the next press, not for itself; out of turn the counter of the round",
        ("1d4", "1d6", "1d6"))
def _():
    from wp.model.character import Maneuver
    s = hero(2)
    s.character = replace(s.character, maneuvers=(Maneuver("run", "Run", moves=True, actions=0),))
    rid = rid_of(s)
    r = s.dispatch("use_maneuver", mid="run")
    assert r.ok, (r.reason, r.params)
    first = st.ticks(tr, s, st.last(tr, s))[0]["text"]
    assert s.dispatch("use_attack", rid=rid).ok
    second = st.ticks(tr, s, st.last(tr, s))[0]["text"]
    assert s.dispatch("free_attack", rid=rid).ok
    return first, second, st.ticks(tr, s, st.last(tr, s))[0]["text"]


@S.case("one press", "a damage with it = one line of the log and one undo", (1, True))
def _():
    s = hero(2)
    before, n = s.character, len(s.fight_lines())
    assert s.dispatch("throw_damage", name="x", sids=("scout",)).ok
    made = len(s.fight_lines()) - n
    s.undo()
    now = s.character
    return made, (now.statuses, now.pools, now.round_uses) == (before.statuses, before.pools, before.round_uses)


@S.case("own ability", "made in the form: a standing switch of the ability, removed with it", (True, "2d6", 0))
def _():
    s = hero(strikes=())
    r = s.dispatch("add_own_ability", title="Fury", strike={"dice": "2d6", "text": "loud"})
    assert r.ok, (r.reason, r.params)
    row = st.ticks(tr, s, attack(s))[0]
    fid = next(f.fid for f in s.character.feats if f.title == "Fury")
    s.set_editor_mode(True)
    assert s.dispatch("remove_taken", collection="feats", oid=fid).ok
    return row["addon"], row["text"], len(st.ticks(tr, s, attack(s)))


if __name__ == "__main__":
    sys.exit(S.run())
