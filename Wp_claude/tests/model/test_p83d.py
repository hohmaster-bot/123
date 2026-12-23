"""Package 83 C (RULES/combat.md "Special attacks"). The hero: level 1, BAB 0, Str 14 (+2), a sword (1d8) of the group
"blades". Hand counted: to hit 0 + 2 = +2, damage 1d8 + 2; the second attack of a round -5.
Run: python Wp_claude/tests/model/test_p83d.py"""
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
from wp.app import roll_text as rt  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model.character import Feat, Item, Special  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p83d")
TMP = tempfile.mkdtemp(prefix="wp_p83d_")
SWORD = ("blades",)


def hero(tag, combat=True, balance=5):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    assert s.dispatch("edit_ability", name="str", base=14).ok
    ch = s.character
    sword = Item(iid="sw", name="Sword", kind="weapon", groups=SWORD, hands=1, damage_medium="1d8", damage_small="1d6",
                 in_hands=True, carried=True, wkind="longsword")
    s.character = replace(ch, items=ch.items + (sword,), balance_current=balance,
                          feats=ch.feats + (Feat(fid="st", title="Guard stance", is_stance=True, cost=0),
                                            Feat(fid="bal", title="Poise", cost=0,
                                                 effects=(Effect("balance_max", 10),))))
    assert s.dispatch("add_pool", name="Spark", max=5, current=0).ok
    if combat:
        assert s.dispatch("start_combat").ok
        s.character = replace(s.character, balance_current=balance)      # the start of a combat may refill it
    return s


def make(s, name, special=None, **kw):
    kw.setdefault("required_tags", SWORD)
    r = s.dispatch("add_maneuver", name=name, special=special, **kw)
    assert r.ok, r.reason
    return r.info["mid"]


def row(s, mid):
    return next(r for r in ar.rows(s) if r["kind"] == "maneuver" and r["id"] == mid)


def numbers(s, mid, i=0):
    e = row(s, mid)["rows"][i]
    return e["to_hit"], e["dice"], e["damage"]


def press(s, mid):
    return s.dispatch("use_maneuver", mid=mid)


def spark(s):
    return next(p.current for p in s.character.pools if p.name == "Spark")


def state(s):
    ch = s.character
    return ch.balance_current, spark(s), actions_current(ch), ch.iterative_count


@S.case("plain", "a record without the new part is an attack with the weapon, as before: +2, 1d8 + 2", ((2, "1d8", 2), 1))
def _():
    s = hero("plain")
    mid = make(s, "Cut")
    before = numbers(s, mid)
    assert press(s, mid).ok
    return before, s.character.iterative_count


@S.case("price", "C2: 2 balance, +2 Spark, 1 action; 2 strikes under a penalty; short balance = nothing happens",
        ([(3, 2, 2, 1), (1, 4, 1, 2), (1, 4, 1, 2)], (1, 2), (-3, "1d8", 2), "short_balance", (2, 1)))
def _():
    s = hero("price")
    mid = make(s, "Peak", {"give_pool": "Spark", "give_amount": 2, "strikes": 1, "strikes_penalized": 2},
               cost_balance=2)
    strikes = [row(s, mid)["strikes"][0]]
    assert press(s, mid).ok
    seen = [state(s)]
    strikes.append(row(s, mid)["strikes"][0])
    second = numbers(s, mid)
    assert press(s, mid).ok
    seen.append(state(s))
    r = press(s, mid)
    seen.append(state(s))
    return seen, tuple(strikes), second, r.reason, tuple(r.params["values"])


@S.case("undo", "one press = one undo: the balance, the resource, the action and the iteration come back", (5, 0, 3, 0))
def _():
    s = hero("undo")
    mid = make(s, "Peak", {"give_pool": "Spark", "give_amount": 2}, cost_balance=2)
    assert press(s, mid).ok
    assert s.undo().ok
    return state(s)


@S.case("own_dice", "own damage 3d6 fire: no Str; the number of the record adds; the tick adds Str",
        (("3d6", 0, ("fire",)), ("3d6", 1, ("fire",)), ("3d6", 2, ("fire",))))
def _():
    s = hero("own")
    base = {"damage_mode": "own", "extra_dice": "3d6", "damage_type": "fire"}
    out = []
    for name, special, kw in (("A", base, {}), ("B", base, {"damage": 1}), ("C", dict(base, add_str=True), {})):
        mid = make(s, name, special, **kw)
        e = row(s, mid)["rows"][0]
        out.append((e["dice"], e["damage"], e["types"]))
    return tuple(out)


@S.case("weapon_dice", "a step higher: 1d8 -> 2d6; two steps: 3d6; plus 1d6 fire beside the weapon; no damage",
        ("2d6", "3d6", ("1d8", 2, [("1d6", "fire")]), ("", 0)))
def _():
    s = hero("dice")
    one = numbers(s, make(s, "A", {"die_steps": 1}))[1]
    two = numbers(s, make(s, "B", {"die_steps": 2}))[1]
    mid = make(s, "C", {"damage_mode": "plus", "extra_dice": "1d6", "damage_type": "fire"})
    e = row(s, mid)["rows"][0]
    none = numbers(s, make(s, "D", {"damage_mode": "none"}))
    return one, two, (e["dice"], e["damage"], [(p[0], p[2]) for p in e["parts"]]), (none[1], none[2])


@S.case("crit", "the threat: as the weapon 20; 2 wider 18; own 14+", (20, 18, 14))
def _():
    s = hero("crit")
    return tuple(row(s, make(s, n, sp))["rows"][0]["crit_range"]
                 for n, sp in (("A", None), ("B", {"crit_wider": 2}), ("C", {"crit_own": 14})))


@S.case("extra", "the extra strike -5: +2 and -3; as the second attack -3 and -8; it never moves the iteration",
        ((2, -5), 1, (-3, -5), 2, True))
def _():
    s = hero("extra")
    s.character = replace(s.character, items=())           # empty hands: an unarmed strike
    mid = make(s, "Elbow", {"with_what": "unarmed", "extra_strikes": 1, "extra_to_hit": -5}, required_tags=())

    def shown():
        r = row(s, mid)
        return r["rows"][0]["to_hit"], r["extra_hit"]
    first = shown()
    assert press(s, mid).ok
    one = s.character.iterative_count
    second = shown()
    text = rt.special(lambda k, **kw: k, dict(row(s, mid), weapon_names=("Fist",)), 0)
    assert press(s, mid).ok
    return first, one, second, s.character.iterative_count, "1d20cs>20-8" in text


@S.case("discharge", "no roll, costs all the Spark, damage = spent, fire: 4 -> damage 4, Spark 0; at 0 refused",
        ((4, ("fire",)), 0, "short_pool", True))
def _():
    s = hero("dis")
    mid = make(s, "Discharge", {"roll": "none", "cost_pool": "Spark", "pool_all": True, "damage_mode": "own",
                                "extra_dice": "spent", "damage_type": "fire"})
    pid = next(p.pid for p in s.character.pools if p.name == "Spark")
    assert s.dispatch("gain_pool", pid=pid, amount="4").ok
    e = row(s, mid)["rows"][0]
    before = (e["damage"], e["types"])
    text = rt.special(lambda k, **kw: k, dict(row(s, mid), weapon_names=("Sword",)), 0)
    assert press(s, mid).ok
    left, again = spark(s), press(s, mid)
    return before, left, again.reason, "1d20" not in text


@S.case("whole_balance", "the whole balance, 0 actions; save Fortitude DC 13; out of combat the price is paid too",
        ((0, 3, 0), ("fort", 13), (0, 3, 0)))
def _():
    out = []
    for tag, combat in (("wb", True), ("wbo", False)):
        s = hero(tag, combat=combat)
        mid = make(s, "Opener", {"balance_all": True, "save_kind": "fort", "save_dc": "13 + style"}, actions=0)
        save = row(s, mid)["save"]
        assert press(s, mid).ok
        out.append((s.character.balance_current, actions_current(s.character), s.character.iterative_count if not combat else 0))
    return out[0], save, out[1]


@S.case("stance", "only in a stance: refused and grey without it, nothing happens; in the stance it works",
        ("special_stance", False, (5, 0, 3, 0), True, True))
def _():
    s = hero("stance")
    mid = make(s, "Deep", {"stance": "st"}, cost_balance=1)
    r, grey, left = press(s, mid), row(s, mid)["available"], state(s)
    assert s.dispatch("set_active_stance", fid="st").ok
    return r.reason, grey, left, row(s, mid)["available"], press(s, mid).ok


@S.case("iteration", "a tick: does not move the iteration; no penalty of it", (1, 1, -3, 2))
def _():
    s = hero("it")
    plain = make(s, "A")
    still = make(s, "B", {"no_advance": True})
    free = make(s, "C", {"no_iterative": True})
    assert press(s, plain).ok
    one = s.character.iterative_count
    assert press(s, still).ok
    two = s.character.iterative_count
    a, c = numbers(s, plain)[0], numbers(s, free)[0]
    return one, two, a, c


@S.case("status", "a status on oneself: used twice it is renewed, never two", (1, 1, True))
def _():
    s = hero("st")
    mid = make(s, "Guard", {"give_status": {"id": "g", "name": "Guarded", "duration": "ticks", "full_ticks": 2,
                                            "effects": [{"target": "ac", "value": -2}]}})
    assert press(s, mid).ok
    one = len([x for x in s.character.statuses if x.name == "Guarded"])
    r = press(s, mid)
    assert r.ok, r.reason
    got = [x for x in s.character.statuses if x.name == "Guarded"]
    return one, len(got), got[0].active and got[0].remaining == 2


@S.case("actions_short", "actions only warn: 3 actions, two presses of 2 -> 0 and a warning", (0, (("actions_short", 2, 1),)))
def _():
    s = hero("as")
    mid = make(s, "Heavy", cost_actions=2)
    assert press(s, mid).ok
    r = press(s, mid)
    return actions_current(s.character), tuple(r.info["warnings"])


@S.case("saved", "compat: the new part is saved and read back; an old record keeps none", (True, None))
def _():
    s = hero("sv")
    a = make(s, "A", {"strikes": 3, "give_status": {"id": "g", "name": "G"}, "only_kinds": ["longsword"]})
    b = make(s, "B")
    got = cio.loads(cio.dumps(s.character))
    by = {m.mid: m for m in got.maneuvers}
    return by[a].special == Special(strikes=3, give_status={"id": "g", "name": "G"}, only_kinds=("longsword",)), by[b].special


if __name__ == "__main__":
    sys.exit(S.run())
