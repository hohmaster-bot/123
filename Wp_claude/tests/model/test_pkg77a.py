"""Package 77, part 0 (owner: "A natural attack can use any stat for to hit, any stat (or none) for damage, and any damage
multiplier (0.5 / 1 / 1.5 ...), exactly like a weapon attack"): RULES/combat.md "Natural attacks". By hand from the rules.
Run: python Wp_claude/tests/model/test_pkg77a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import form_tables as ft  # noqa: E402
from wp.app import forms  # noqa: E402
from wp.catalog.feats_catalog import FINESSE  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import natural as na  # noqa: E402
from wp.core.natural import NaturalAttack  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model.character import Feat  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg77a")


def hero(attack, stats=None, feats=()):
    ch = ck.hero(stats=stats or {"str": 16, "dex": 14})
    return replace(ch, feats=(Feat("mine", "Mine", natural_attacks=(attack,)),) + tuple(feats))


def row(ch):
    return next(r for r in (ar.attack_row(ch, a) for a in av.all_attacks(ch)) if r["from"])


def nums(stats=None, feats=(), **kw):
    r = row(hero(NaturalAttack("claws", dice="1d6", **kw), stats, feats))
    return r["to_hit"], r["damage"]


@S.case("default", "nothing set: Str 16 to hit and to damage x1, as in package 76", (3, 3))
def _():
    return nums()


@S.case("damage-stat", "to hit Dex 14 and to damage Dex; to hit Str and to damage Dex; no stat to damage", ((2, 2), (3, 2), (3, 0)))
def _():
    return nums(stat="dex", damage_stat="dex"), nums(damage_stat="dex"), nums(damage_stat="none")


@S.case("mult", "Str +3 x0.5 = 1, x1.5 = 4 (rounded down), x2 = 6; Dex +2 x1.5 = 3; Str 6 = -2 counts once also with x1.5",
        (1, 4, 6, 3, -2))
def _():
    return (nums(damage_mult=0.5)[1], nums(damage_mult=1.5)[1], nums(damage_mult=2)[1], nums(damage_stat="dex", damage_mult=1.5)[1],
            nums({"str": 6, "dex": 14}, damage_mult=1.5)[1])


@S.case("kind", "a ranged one (spines): Dex to hit, no stat to damage; a thrown one: Dex to hit, Str to damage; the row says the kind",
        ((2, 0), (2, 3), "ranged"))
def _():
    return (nums(attack_kind="ranged"), nums(attack_kind="thrown"),
            row(hero(NaturalAttack("s", attack_kind="ranged")))["type"])


@S.case("finesse", "Dex 18, finesse: with the Finesse feat Dex to hit (+4), Str to damage; without the feat Str", ((4, 3), (3, 3)))
def _():
    st = {"str": 16, "dex": 18}
    return nums(st, (Feat("fin", "Finesse", flags=(FINESSE,)),), finesse=True), nums(st, finesse=True)


@S.case("keen", "crit from 19, keen: from 17", 17)
def _():
    return row(hero(NaturalAttack("a", crit_range=19, keen=True)))["crit_range"]


@S.case("series", "its own series penalty -3: the next attack 3 - 3 = 0", (3, 0))
def _():
    ch = hero(NaturalAttack("a", iterative_step=-3))
    r = row(ch)
    return r["to_hit"], row(dispatch(ch, "use_attack", rid=r["id"]).state)["to_hit"]


@S.case("reactions", "it costs 1 reaction: 1 -> 0, the second time it is refused; the row shows the price (3 actions, 1 reaction)",
        (0, "not_enough_reactions", (3, 1)))
def _():
    from wp.commands import reaction_cmds as rc
    from wp.commands.base import CommandError
    ch = hero(NaturalAttack("a", cost_reactions=1, cost_actions=3))
    r = row(ch)
    after = dispatch(ch, "use_attack", rid=r["id"]).state
    try:
        dispatch(after, "use_attack", rid=r["id"])
        why = ""
    except CommandError as e:
        why = e.reason
    return rc.reactions_current(after), why, r["cost"]


FULL = NaturalAttack("claws", "Claws", "1d6", "slashing", "1d4", "fire", "dex", 19, 3, "thrown", "wis", 1.5, True, True, -3, 1, 2)


@S.case("kept", "every setting is saved and loaded, and goes to a catalog entry and back", (True, (FULL,)))
def _():
    ch = hero(FULL)
    return cio.loads(cio.dumps(ch)) == ch, na.from_data(na.to_data((FULL,)))


@S.case("catalog-row", "a new row of a catalog entry starts with the defaults (crit 20 x2, no factor), is accepted as it is and writes only "
        "what differs; a factor 0 is written", (("20", "2", ""), {"id": "bite", "name": "Bite", "dice": "1d6"}, 0))
def _():
    s = _session()
    f = forms._table(s, "catalog:feats", "natural_attacks", [])
    raw = dict(ft.default_row(f), name="Bite", dice="1d6")
    one = ft.parse_table(f, [raw])[0]
    return ((raw["crit_range"], raw["crit_mult"], raw["damage_mult"]), one, ft.parse_table(f, [dict(raw, damage_mult="0")])[0]["damage_mult"])


@S.case("bad-mult", "a factor above 10 or a word is refused in the form", ("form.bad_row", "form.bad_row"))
def _():
    s = _session()
    f = forms._table(s, "feats", "natural_attacks", ())
    out = []
    for bad in ("11", "half"):
        try:
            ft.parse_table(f, [dict(ft.default_row(f), damage_mult=bad)])
            out.append("")
        except forms.FormError as e:
            out.append(e.key)
    return tuple(out)


@S.case("weapon", "the same settings of a weapon attack are in its form (they were only in the core)", (True, True, "0.5"))
def _():
    from wp.model.character import AttackRecord, Item
    s = _session()
    s.character = replace(ck.hero(), items=(Item("sword", "Sword", kind="weapon"),), attacks=(AttackRecord("r", "sword", "g"),))
    f = {x.key: x for x in forms.fields(s, "attacks", "r")}
    return ("none" in f["damage_stat"].choices, "dex" in f["stat"].choices, str(forms.parse(f["damage_mult"], "0,5")))


def _session():
    import tempfile
    from wp.app.session import Session
    d = tempfile.mkdtemp(prefix="wp77a_")
    return Session(os.path.join(d, "c"), os.path.join(d, "s"))


sys.exit(S.run())
