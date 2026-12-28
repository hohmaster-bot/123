"""Package 76 D (owner: claws, a bite, a tail, horns ... are attack rows like the unarmed one, given by a source): the numbers of
the natural attacks (RULES/combat.md "Natural attacks", wp/model/natural.py). By hand from the rules.
Run: python Wp_claude/tests/model/test_pkg76d.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.core.natural import NaturalAttack  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import Feat, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg76d")
TAIL = next(e for e in cs.load_shipped("race_abilities").entries if e["id"] == "dragon_tail")
CLAWS = NaturalAttack("claws", "Claws", "1d6", "slashing", "1d4", "fire", "dex", 19, 3)
SWORD = Item(iid="sword", name="Sword", kind="weapon", hands=2, in_hands=True, groups=("long_swords",), damage_medium="1d10")


def rows(ch):
    return [ar.attack_row(ch, a) for a in av.all_attacks(ch)]


def natural(ch):
    return [r for r in rows(ch) if r["from"]]


def rahim(**kw):
    return dispatch(ck.hero(stats={"str": 16, "dex": 14}, **kw), "catalog_add", kind="race_abilities", entry=TAIL).state


@S.case("tail", "the Dragon tail of the Rahim: 1d8 and Str 16 = +3 to hit and to damage, crit 20 x2, from \"Dragon tail\"",
        (1, "1d8", 3, 3, (), (20, 2), True))
def _():
    got = natural(rahim())
    r = got[0]
    return (len(got), r["dice"], r["to_hit"], r["damage"], r["types"], (r["crit_range"], r["crit_mult"]),
            r["from"] == TAIL["name"])


@S.case("no-hands", "a two-handed sword in the hands: the tail and the unarmed attack stay, the tail is available and nothing is "
        "missing; the sword is the only primary record", (["long_swords", "unarmed_combat", "natural"], True, (), ["sword"]))
def _():
    ch = replace(rahim(), items=(SWORD,))
    ch = dispatch(ch, "add_attack", iid="sword", grip="two").state
    r = natural(ch)[0]
    return [x["group"] for x in rows(ch)], r["available"], r["missing"], [p.item for p in rec.primary(ch)]


@S.case("iterative", "using the tail counts as an attack: the next one has the iterative penalty, -5", (3, 3 - 5))
def _():
    ch = rahim()
    first = natural(ch)[0]
    after = dispatch(ch, "use_attack", rid=first["id"]).state
    return first["to_hit"], natural(after)[0]["to_hit"]


@S.case("own", "own claws: Dex 14 to hit (+2), Str to damage (+3), slashing, + 1d4 fire beside, crit from 19 x3",
        (2, 3, ("slashing",), (("1d4", 0, "fire"),), (19, 3)))
def _():
    ch = replace(ck.hero(stats={"str": 16, "dex": 14}), feats=(Feat("mine", "Mine", natural_attacks=(CLAWS,)),))
    r = natural(ch)[0]
    return r["to_hit"], r["damage"], r["types"], tuple(p[:3] for p in r["parts"]), (r["crit_range"], r["crit_mult"])


@S.case("status", "a transformation (a status): its attacks are there only while it is on; an item gives them only while it is worn",
        ([0, 1, 0], [0, 1]))
def _():
    st = Status("Wolf", sid="wolf", active=False, natural_attacks=(NaturalAttack("bite", dice="1d6"),))
    ch = replace(ck.hero(), statuses=(st,))
    on = dispatch(ch, "activate_status", sid="wolf").state
    off = dispatch(on, "remove_status", sid="wolf").state
    mask = Item(iid="mask", name="Mask", slot="head", natural_attacks=(NaturalAttack("horns", dice="1d4"),))
    return ([len(natural(c)) for c in (ch, on, off)],
            [len(natural(replace(ck.hero(), items=(replace(mask, equipped=e),)))) for e in (False, True)])


@S.case("bonus", "a bonus to every attack reaches it (+1); a bonus of the group \"natural\" (+2) reaches it and the unarmed attack too "
        "(+1 +2 = 3, the owner 2026-12-28, package 94B); a bonus of a weapon does not", ((6, 3), 3))
def _():
    buff = Status("Buff", sid="b", effects=(Effect("attack", 1), Effect("attack", 2, weapon="natural"), Effect("attack", 9, weapon="sword")))
    ch = replace(ck.hero(stats={"str": 16}), statuses=(buff,), feats=(Feat("mine", natural_attacks=(NaturalAttack("bite", "Bite"),)),))
    r = {x["group"]: x["to_hit"] for x in rows(ch)}
    return (r["natural"], r["unarmed_combat"] - 3), r["natural"] - 3


@S.case("name", "without a name it is called after its source", ["Wolf"])
def _():
    ch = replace(ck.hero(), statuses=(Status("Wolf", sid="w", natural_attacks=(NaturalAttack("a", dice="1d6"),)),))
    return [r["name"] for r in natural(ch)]


@S.case("kept", "saved and loaded the same; a status put into an own source and back keeps its attacks", (True, True))
def _():
    ch = rahim()
    st = Status("Wolf", sid="w", natural_attacks=(CLAWS, NaturalAttack("bite", dice="1d6")))
    entry = dict(convert.entry_from_status(st), id="wolf")
    return cio.loads(cio.dumps(ch)) == ch, convert.status_from_entry(entry).natural_attacks == st.natural_attacks


@S.case("journal", "the journal names the attack by its name, not by an id", True)
def _():
    ch = rahim()
    r = natural(ch)[0]
    return dispatch(ch, "use_attack", rid=r["id"]).state.log[-1].names.get("rid") == r["name"] == TAIL["natural_attacks"][0]["name"]


@S.case("journal-source", "an attack without a name of its own: the journal says the name of its source", "Wolf")
def _():
    ch = replace(ck.hero(), statuses=(Status("Wolf", sid="w", natural_attacks=(NaturalAttack("a", dice="1d6"),)),))
    return dispatch(ch, "use_attack", rid=natural(ch)[0]["id"]).state.log[-1].names.get("rid")


@S.case("removed", "the ability gone, the attack gone", 0)
def _():
    return len(natural(dispatch(rahim(), "remove_feat", fid="dragon_tail").state))


sys.exit(S.run())
