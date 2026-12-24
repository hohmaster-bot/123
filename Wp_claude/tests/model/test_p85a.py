"""Package 85 part 0.1 (RULES/weapons.md "A weapon with its own name continues its style"): a knife trained by name
BEFORE a style was written on it. Its parents are the groups it has now; its level is the larger of its own and the level
of the group it continues; an empty bonus slot takes the pick of that group. Expected numbers by hand: Str 10, BAB 0,
the knife needs level 3; "attack +1" and "crit +1" of the style -> to hit +1, a crit from 19.
Run: python Wp_claude/tests/model/test_p85a.py"""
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
from wp.core import effects as ef  # noqa: E402
from wp.core import weapons as wpn  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import Item, WeaponEntry  # noqa: E402

S = Suite("test_p85a")
TMP = tempfile.mkdtemp(prefix="wp_p85a_")
NAMED = "named:knife"


def node(gid, level, style=False, picks=(), parents=()):
    return WeaponEntry(wpn.Weapon(name=gid, grades=level, parents=parents), title=gid, style=style,
                       picks=tuple(wpn.Pick(s, b) for s, b in picks))


def hero(tag, groups=("plain", "sty"), named=0, named_picks=(), sty=6,
         sty_picks=((5, "attack_1"), (6, "crit_1")), plain=0, continues="", extra=()):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    ch = s.character
    knife = Item(iid="knife", name="Knife", kind="weapon", groups=groups, hands=1, damage_medium="1d4",
                 in_hands=True, carried=True, required_level=3, continues=continues)
    nodes = (node("plain", plain), node("sty", sty, True, sty_picks),
             node(NAMED, named, picks=named_picks, parents=("plain",))) + extra    # trained before the style
    status = ef.Status("Three", sid="three", attacks=3, attack_group="sty", active=True)
    s.character = replace(ch, items=ch.items + (knife,), weapons=ch.weapons + nodes, statuses=(status,))
    return s


def numbers(s):
    """(level of the named knife, the way of its attack, to hit, the crit from, the picks that count)."""
    ch = s.character
    r = next(x for x in rec.visible(ch) if x.item == "knife")
    a = av.attack(ch, r)
    picks = tuple((p.slot, p.bonus, src) for p, src in mst.picks_of(ch, NAMED))
    return mst.level(ch, NAMED), r.group, a.to_hit, a.crit_range, picks


def hit(s):
    """The attacks of the status used after one ordinary attack of the knife."""
    r = next(x for x in rec.visible(s.character) if x.item == "knife")
    assert s.dispatch("start_combat").ok
    got = s.dispatch("use_attack", rid=r.rid)
    assert got.ok, got.reason
    return s.character.statuses[0].attacks_used


@S.case("style-later", "style 6 with picks in 5 and 6, the knife by name 0 -> level 6, both picks, to hit +1, crit 19; "
        "the status of the style counts its attack", ((6, NAMED, 1, 19, ((5, "attack_1", "sty"), (6, "crit_1", "sty"))), 1))
def _():
    s = hero("later")
    return numbers(s), hit(s)


@S.case("own-first", "knife 7 with its own pick in 5 (parry) -> own in 5, the style's in 6, 7 free",
        ((7, NAMED, 0, 19, ((5, "parry_1", ""), (6, "crit_1", "sty"))), (7,), 1))
def _():
    s = hero("own", named=7, named_picks=((5, "parry_1"),))
    return numbers(s), mst.free_slots(s.character, NAMED), hit(s)


@S.case("repeat", "its own attack +1 in 6: the style's attack +1 in 5 would be a second one at a specialist slot: left "
        "out, to hit +1 and not +2", ((6, NAMED, 1, 20, ((6, "attack_1", ""),)), (5,)))
def _():
    s = hero("repeat", named_picks=((6, "attack_1"),))
    return numbers(s), mst.free_slots(s.character, NAMED)


@S.case("style-off", "the style taken off the knife: level 0, no picks, -4 (needs 3)", ((0, NAMED, -4, 20, ()), 0))
def _():
    s = hero("off", groups=("plain",))
    return numbers(s), hit(s)


@S.case("two-groups", "a plain group 8 and the style 6: automatic continues the style; chosen 'plain' -> level 8",
        (("sty", 6), ("plain", 8), 1))
def _():
    a = hero("two", plain=8)
    first = mst.continued(a.character, a.character.item("knife")), mst.level(a.character, NAMED)
    b = hero("two2", plain=8, continues="plain")
    second = mst.continued(b.character, b.character.item("knife")), mst.level(b.character, NAMED)
    return first, second, hit(b)              # the knife is of the style too, whatever it continues


@S.case("parents-now", "the parents of the named weapon are the groups of the knife now; gone -> the stored ones",
        (("plain", "sty"), ("plain",)))
def _():
    s = hero("parents")
    now = s.character.weapon_catalog()[NAMED].parents
    gone = replace(s.character, items=tuple(x for x in s.character.items if x.iid != "knife"))
    return now, gone.weapon_catalog()[NAMED].parents


@S.case("lend", "the level of the continued style opens nothing of another group of the knife", (6, 0))
def _():
    s = hero("lend")
    it = s.character.item("knife")
    return mst.level_with(s.character, it, "sty"), mst.level_with(s.character, it, "plain")


@S.case("choose-expert", "style 8 with three specialist picks: the knife may choose its own expert bonus in 8", True)
def _():
    s = hero("expert", sty=8, sty_picks=((5, "attack_1"), (6, "crit_1"), (7, "parry_1")))
    r = s.dispatch("set_mastery_pick", wid=NAMED, slot=8, bonus="hp_1")
    return r.ok or r.reason


@S.case("words", "the sheet says where a taken pick came from", True)
def _():
    from wp.app import mastery_data as md
    s = hero("words")
    return "sty" in md.taken_texts(s, NAMED).get(5, "")


@S.case("continues-command", "the field 'continues' is kept at the thing; a group it does not have is refused",
        ("plain", False, ""))
def _():
    s = hero("cmd", plain=8)
    s.dispatch("set_weapon_continues", iid="knife", group="plain")
    kept = s.character.item("knife").continues
    bad = s.dispatch("set_weapon_continues", iid="knife", group="nothing").ok
    s.dispatch("set_weapon_continues", iid="knife", group="")
    return kept, bad, s.character.item("knife").continues


if __name__ == "__main__":
    sys.exit(S.run())
