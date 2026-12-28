"""Package 87B B-1.7 (RULES/weapons.md "A style has its own list of weapons"): a style is a weapon group with a list of its
own; one plain dagger for every style, the level it needs belongs to the pair; the choice of the style; old files.
The levels by hand from the owner's documents: 3 = the third grade (dagger, wand, long bow), 4 = strings, composite bow,
6 = liquid flame, CQB. Run: python Wp_claude/tests/model/test_p87b_styles.py"""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_p85b as kit  # noqa: E402  (it puts the paths)
from _runner import Suite  # noqa: E402

from wp.app import style_pick  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p87b_styles")
ME, NINIA, SEMPER, BASIC = kit.ME, kit.NINIA, kit.SEMPER, "basic_simple"


def tr(key, **p):
    return i18n.t(key, "ru", **p)


def penalty(s, gid=None):
    """The penalty of the weapon in the hands with the style gid (None = as the program uses it)."""
    ch = s.character
    it = next(x for x in ch.items if x.in_hands)
    record = next(r for r in rec.visible(ch) if r.item == it.iid)
    return av.qualification(ch, replace(record, group=gid) if gid else record, it)


@S.case("levels", "the first level without the -4 in the style, by its own list", {
    "dagger": 3, "nikola_ritual_dagger": 3, "me_knuckles": 3, "liquid_flame": 6, "verdante_wand": 3, "string_instrument": 4,
    "wind_instrument": 4, "longbow": 3, "composite_longbow": 4, "siege_bow": 4, "cqb": 6})
def _():
    of = {"verdante_wand": NINIA, "string_instrument": NINIA, "wind_instrument": NINIA, "longbow": SEMPER,
          "composite_longbow": SEMPER, "siege_bow": SEMPER, "cqb": SEMPER}
    out = {}
    for wid in ("dagger", "nikola_ritual_dagger", "me_knuckles", "liquid_flame", "verdante_wand", "string_instrument",
                "wind_instrument", "longbow", "composite_longbow", "siege_bow", "cqb"):
        gid = of.get(wid, ME)
        out[wid] = next(n for n in range(1, 13) if penalty(kit.hero(gid, n, (wid,), stance=False), gid) == 0)
    return out


@S.case("dagger-techniques", "the plain dagger opens what the dagger of the style opened (level 7: the thorn)", True)
def _():
    a, b = (kit.opened(kit.hero(ME, 7, (wid,))) for wid in ("dagger", "me_dagger"))
    return a == b and "ship" in a.split()


@S.case("best", "by itself: below the level the basic way without the -4; from it on the style", ((BASIC, 0), (ME, 0)))
def _():
    out = []
    for n in (2, 3):
        s = kit.hero(ME, n, ("dagger",), stance=False)
        it = next(x for x in s.character.items if x.in_hands)
        out.append((mst.auto_way(s.character, it), penalty(s)))
    return tuple(out)


@S.case("choice", "two trained ones: asked; chosen at once in the row and in the attack record, free, one undo; then no question",
        ([ME, "contact"], "contact", "contact", 0, "", 0))
def _():
    s = kit.hero(ME, 5, ("stiletto",), stance=False)          # a thing of Contact; the style names its kind here
    kit.take(s, "weapon_groups", "contact")
    ch = s.character
    s.character = replace(ch, weapons=tuple(
        replace(e, weapon=replace(e.weapon, grades=4)) if e.gid == "contact" else replace(e, arms=e.arms + (("stiletto", 3),))
        for e in ch.weapons), in_combat=True, actions_current=3)
    it = next(x for x in s.character.items if x.in_hands)
    asked = sorted((g for g, _n, _now in style_pick.to_ask(s, it.iid)), reverse=True)
    had = s.character.actions_current
    kit.run(s, "set_weapon_continues", iid=it.iid, group="contact")
    record = next(r for r in rec.visible(s.character) if r.item == it.iid)
    now = next(g for g, _n, on in style_pick.options(s, it.iid) if on)
    spent, left = had - s.character.actions_current, len(style_pick.to_ask(s, it.iid))
    s.undo()
    return asked, record.group, now, spent, s.character.item(it.iid).continues, left


@S.case("one-choice", "the use and \"continues\" are one choice", (BASIC, ""))
def _():
    s = kit.hero(ME, 5, ("dagger",), stance=False)
    iid = next(x for x in s.character.items if x.in_hands).iid
    kit.run(s, "set_weapon_use", iid=iid, way=BASIC)
    first = s.character.item(iid).continues
    kit.run(s, "set_weapon_use", iid=iid, way="")
    return first, s.character.item(iid).continues


@S.case("why", "why the -4 stands: what is needed, what he has, the price of the next level", (True, True, True, ""))
def _():
    s = kit.hero(ME, 1, ("liquid_flame",), stance=False)
    iid = next(x for x in s.character.items if x.in_hands).iid
    text = style_pick.lack(s, ME, iid, tr)
    ok = kit.hero(ME, 6, ("liquid_flame",), stance=False)
    jid = next(x for x in ok.character.items if x.in_hands).iid
    return (tr("mastery.level.6") in text, tr("mastery.level.1") in text, any(c.isdigit() for c in text),
            style_pick.lack(ok, ME, jid, tr))


@S.case("one-entry", "the double dagger is not offered; its entry stays for old characters", (False, True, True))
def _():
    from wp.app import creation_view as cv
    from wp.app import module_view as mv
    s = kit.hero(ME, 3)
    ids = [e["id"] for e in mv.listed(s, cv.entries(s, "weapons"))]
    return "me_dagger" in ids, "dagger" in ids, ui_data.catalog_entry(s, "weapons", "me_dagger") is not None


@S.case("old-file", "a file of the version before: the style learns its list, the old dagger is a dagger and keeps its name; no "
                    "-4 at the third level in the style, the thorn at the seventh", (True, "dagger", (BASIC, "rn_thrown"), True, 0, True))
def _():
    s = kit.hero(ME, 7, ("me_dagger",), stance=False)
    ch = s.character
    with open(os.path.join(HERE, "..", "..", "..", "wp", "rules_data", "entry_changes.json"), encoding="utf-8") as f:
        was = mst.node_from_entry(json.load(f)["groups"]["2026.12.25.1"][ME])
    ch = replace(ch, weapons=tuple(replace(e, arms=(), maneuvers=was.maneuvers, lines=was.lines) if e.gid == ME else e
                                   for e in ch.weapons),
                 items=tuple(replace(x, wkind="me_dagger", groups=(ME,), required_level=3) if x.in_hands else x for x in ch.items))
    data = json.loads(cio.dumps(ch))
    data["app"] = "2026.12.24.9"
    new = cio.loads(json.dumps(data))
    it = next(x for x in new.items if x.in_hands)
    s.character = new
    return (bool(next(e for e in new.weapons if e.gid == ME).arms), it.wkind, it.groups, "liquescit" in it.name, penalty(s, ME),
            "ship" in kit.opened(s).split())


if __name__ == "__main__":
    sys.exit(S.run())
