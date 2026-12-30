"""Package 102 (queue task 84, A12) [OWNER 30 Dec 05:08 / 05:11]: a weapon is learned inside ONE group or style: fists in the style leave "Contact"
untrained; a kind of weapon (scale 2) costs 60 a grade and 100 the basics. By hand from RULES/weapons.md: basics 50 / 100 / 150, + (5 - 1) = 4 grades.
ASCII only. Run: python Wp_claude/tests/model/test_p102_ways.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import wp_tmp  # noqa: E402,F401

from wp.app import mastery_data as md  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import records as rec  # noqa: E402

S = Suite("test_p102_ways")
STYLE, CONTACT, STAVES = "me_liquescit", "contact", "rn_staves"
FIST = mst.way_id(mst.FIST, STYLE)
STAFF = mst.way_id(mst.KIND + "quarterstaff", STAVES)


def hero(training=150):
    folder = tempfile.mkdtemp(prefix="wp_ways_")
    s = Session(os.path.join(folder, "characters"), os.path.join(folder, "settings"))
    s.new_player("hero")
    from wp.app import ui_data
    assert s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", "ranniag")).ok
    s.character = replace(s.character, training=training)
    s.set_editor_mode(True)
    return s


def buy(s, command, wid):
    r = s.dispatch(command, **md.node_params(s, wid))
    assert r.ok, (r.reason, r.params)
    return s


def staff(s, entry="rn_staff", iid="stick"):
    e = next(x for x in md.kinds(s) if x["id"] == entry)
    from wp.app import ui_data
    r = s.dispatch("catalog_add", **ui_data.take_params(s, "weapons", e["id"]))
    assert r.ok, r.reason
    return s.character.items[-1]


def bare(s):
    return next(r for r in rec.visible(s.character) if r.item == rec.UNARMED)


@S.case("fists", "150 training: the basics of the fists in the style cost 50 -> level 4 there; Contact stays 0; the bare hand strikes the way of the style "
        "without the -4 (it needs 3); chosen 'Contact' it has the -4 again",
        (100, 4, 0, FIST, 0, (CONTACT, -4)))
def _():
    s = buy(hero(), "buy_combat_basics", FIST)
    ch = s.character
    pen = lambda ch, r: -4 if mst.unskilled(ch, r.group, next((i for i in ch.items if i.iid == r.item), _card())) else 0      # noqa: E731
    first = ch.training, mst.level_with(ch, None, STYLE), mst.level_with(ch, None, CONTACT), bare(s).group, pen(ch, bare(s))
    assert s.dispatch("set_weapon_use", iid=next(i.iid for i in ch.items if itm.unarmed(i)), way=CONTACT).ok
    r = bare(s)
    return first + ((r.group, pen(s.character, r)),)


def _card():
    from wp.model.character import Item
    return Item("unarmed", "Fists", kind="weapon", groups=(CONTACT,), required_level=4)


@S.case("other-way", "the other way round: fists learned in Contact give nothing in the style; both can be learned, each is paid (150 - 50 - 50)",
        ((4, 0), (4, 4), 50))
def _():
    s = buy(hero(), "buy_combat_basics", mst.way_id(mst.FIST, CONTACT))
    first = tuple(mst.level_with(s.character, None, g) for g in (CONTACT, STYLE))
    buy(s, "buy_combat_basics", FIST)
    return first, tuple(mst.level_with(s.character, None, g) for g in (CONTACT, STYLE)), s.character.training


@S.case("kind", "Clementine: fists 50 and staves as a kind 100 of 150 training: level 4 with every staff, 0 left; a staff of the catalog and a thing that counts "
        "as one have it, a sword has not; the group itself stays 0", (0, 4, 4, 0, 0))
def _():
    s = buy(buy(hero(), "buy_combat_basics", FIST), "buy_combat_basics", STAFF)
    it = staff(s)
    ch = s.character
    like, other = replace(it, iid="own", source="own", name="Own"), replace(it, iid="sword", source="own", wkind="rn_longsword")
    return ch.training, mst.level_with(ch, it, STAVES), mst.level_with(ch, like, STAVES), mst.level_with(ch, other, STAVES), mst.level(ch, STAVES)


@S.case("price", "a grade: named 30, kind 60, group 90; the basics 50 / 100 / 150", ((30, 50), (60, 100), (90, 150)))
def _():
    from wp.app import purchases as pu
    s = hero(1000)
    return tuple(tuple(pu.price_of(s.character, c, md.node_params(s, w)) for c in ("buy_weapon_grade", "buy_combat_basics")) for w in (FIST, STAFF, STAVES))


@S.case("no-sum", "the whole group bought later for 150 does not make 8: level 4 with the staff", (4, 4))
def _():
    s = buy(buy(hero(250), "buy_combat_basics", STAFF), "buy_combat_basics", STAVES)
    return mst.level(s.character, STAFF), mst.level_with(s.character, staff(s), STAVES)


@S.case("best", "inside one way the best node counts: the staff by its own name 1 grade over the kind's 4 = 5; its attack goes that way", (5, True))
def _():
    s = buy(hero(1000), "buy_combat_basics", STAFF)
    it = staff(s)
    own = mst.way_id(mst.named_id(it.iid), STAVES)
    buy(s, "buy_weapon_grade", own)
    return mst.level_with(s.character, it, STAVES), mst.auto_way(s.character, s.character.item(it.iid)) == own


@S.case("own-style", "an own style that lists the staff offers it a second time and does not get the level of Staves", (True, 0, 4))
def _():
    s = hero(1000)
    entry = {"id": "own_style", "name": "Mine", "style": True, "scale": 3, "difficulty": 1, "parents": [], "arms": [{"kind": "quarterstaff", "level": 3}]}
    done = s.catalog_command("weapon_groups", "catalog_add_entry", fields=entry)
    assert done.ok, done.reason
    gid = done.info["id"]
    buy(s, "buy_combat_basics", STAFF)
    it = staff(s)
    offered = gid in md.kind_ways(s)["quarterstaff"][1]
    mine = mst.way_id(mst.KIND + "quarterstaff", gid)
    buy(s, "buy_weapon_grade", mine)
    s.dispatch("set_mastery", **dict(md.node_params(s, mine), grades=0))
    return offered, mst.level_with(s.character, it, gid), mst.level_with(s.character, it, STAVES)


@S.case("old", "an old hero: the node of a weapon by its name stands under all groups as before and keeps its level", (3, 3, 3))
def _():
    s = hero(1000)
    e = "rn_dagger"
    it = staff(s, e)
    wid = mst.named_id(it.iid)
    assert s.dispatch("set_mastery", **dict(md.node_params(s, wid), grades=3)).ok, "set"
    return tuple(mst.level_with(s.character, s.character.item(it.iid), g) for g in it.groups) + (mst.level(s.character, wid),)


if __name__ == "__main__":
    sys.exit(S.run())
