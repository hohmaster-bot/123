"""Package 84 part 0.5 (RULES/combat.md "Techniques of a group"): a technique of a group / style works with a weapon when
THE LEVEL (the group, a variety inside it, the weapon trained by its own name; never another group of the thing) is at
least the larger of the level the weapon itself needs and the level written at the technique. Weapon A needs 4, weapon
B needs 6; T0 has no level, T5 is from 5, TA is of weapon A alone from 4. Counted by hand.
Run: python Wp_claude/tests/model/test_p84b.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.core import weapons as wpn  # noqa: E402
from wp.model import maneuver_view as mv  # noqa: E402
from wp.model.character import AttackRecord, Item, WeaponEntry  # noqa: E402
from wp.model.maneuver_records import Maneuver, Special  # noqa: E402

S = Suite("test_p84b")
TMP = tempfile.mkdtemp(prefix="wp_p84b_")
TECHNIQUES = (Maneuver("t0", "T0"), Maneuver("t5", "T5", required_level=5),
              Maneuver("ta", "TA", required_level=4, special=Special(only_kinds=("a",))))


def node(gid, level, basic=False, maneuvers=()):
    return WeaponEntry(wpn.Weapon(name=gid, grades=level, basic=basic), title=gid, maneuvers=maneuvers)


def weapon(iid, kind, need, groups=("g",)):
    return Item(iid=iid, name=iid.upper(), kind="weapon", groups=groups, hands=1, damage_medium="1d6",
                in_hands=True, carried=True, wkind=kind, required_level=need)


def hero(tag, level=0, named=None, other=None, basic=False, records=()):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    ch = s.character
    groups = ("g",) if other is None else ("g", "other")
    nodes = (node("g", level, basic, TECHNIQUES),)
    if named is not None:
        nodes += (node("named:wa", named),)
    if other is not None:
        nodes += (node("other", other),)
    s.character = replace(ch, items=ch.items + (weapon("wa", "a", 4, groups), weapon("wb", "b", 6, groups)),
                          weapons=ch.weapons + nodes, attacks=ch.attacks + tuple(records))
    r = s.dispatch("add_entry", collection="items", record=Item("rope", "Rope", carried=True))
    assert r.ok, r.message                                    # any command: the group brings its techniques
    return s


def state(s, mid):
    """(the weapons it works with now, the level said when with none)."""
    view = mv.view_one(s.character, next(m for m in s.character.maneuvers if m.mid == "g." + mid))
    open_ = tuple(w.item for w in view.weapons if not w.need)
    said = next((int(x[len(mv.GROUP_LEVEL):]) for x in view.reasons if x.startswith(mv.GROUP_LEVEL)), 0)
    return open_, said


def all_three(s):
    return tuple(state(s, m) for m in ("t0", "t5", "ta"))


A, BOTH, NONE = ("wa",), ("wa", "wb"), ()
WANT = {3: ((NONE, 4), (NONE, 5), (NONE, 4)),
        4: ((A, 0), (NONE, 5), (A, 0)),
        5: ((A, 0), (A, 0), (A, 0)),
        6: ((BOTH, 0), (BOTH, 0), (A, 0))}


@S.case("group", "the group at 3, 4, 5, 6", tuple(WANT[n] for n in (3, 4, 5, 6)))
def _():
    return tuple(all_three(hero("g%d" % n, level=n)) for n in (3, 4, 5, 6))


@S.case("named", "the group at 0, weapon A trained by its own name: it opens with A only",
        tuple(tuple((tuple(x for x in open_ if x == "wa"), said) for open_, said in WANT[n]) for n in (3, 4, 5, 6)))
def _():
    return tuple(all_three(hero("n%d" % n, named=n)) for n in (3, 4, 5, 6))


@S.case("other", "another group of the thing at 12 opens nothing", ((NONE, 4), (NONE, 5), (NONE, 4)))
def _():
    return all_three(hero("other", other=12))


@S.case("basic", "a group without qualification: only the level written at the technique",
        ((BOTH, 0), (NONE, 5), (NONE, 4)))
def _():
    return all_three(hero("basic", level=3, basic=True))


@S.case("numbers", "the numbers are of the way of THIS group, though the attack of the weapon is of the other one",
        ("g", "other"))
def _():
    s = hero("numbers", level=6, other=12, records=(AttackRecord(rid="r1", item="wa", group="other"),))
    view = mv.view_one(s.character, next(m for m in s.character.maneuvers if m.mid == "g.t0"))
    entry = next(w for w in view.weapons if w.item == "wa")
    return entry.view.group, s.character.attacks[0].group


@S.case("press", "a press with the weapon below its level is refused and names that level; the other one works",
        ("special_level", 6, True))
def _():
    s = hero("press", level=4)
    rid = {w.item: w.record for w in mv.view_one(s.character, next(
        m for m in s.character.maneuvers if m.mid == "g.t0")).weapons}
    no = s.dispatch("use_maneuver", mid="g.t0", record=rid["wb"])
    yes = s.dispatch("use_maneuver", mid="g.t0", record=rid["wa"])
    return no.reason, no.params["values"][1], yes.ok


if __name__ == "__main__":
    sys.exit(S.run())
