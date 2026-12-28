"""Package 94 C (the check of part A): the tower shield, the end of a combat, the throw of a dagger. Numbers by hand from RULES.
Run: python Wp_claude/tests/model/test_p94_repairs.py"""
import json
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

from wp.catalog import convert  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import attack_view as av  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.storage import entry_fill as ef  # noqa: E402

S = Suite("test_p94_repairs")


def entry(kind, eid):
    rows = []
    for name in sorted(os.listdir(os.path.join(ROOT, "wp", "catalog", "data"))):
        if name.split(".")[0].split("__")[0] == kind:
            with open(os.path.join(ROOT, "wp", "catalog", "data", name), encoding="utf-8") as f:
                rows += json.load(f)["entries"]
    return next(e for e in rows if e["id"] == eid)


def _item(kind, eid, iid):
    return convert.entry_to_item(kind, entry(kind, eid), iid)


def sword(shield=None):
    """To hit of a longsword in the main hand, with or without a thing in the other one."""
    it = replace(_item("weapons", "rn_longsword", "sword"), equipped=True, in_hands=1, hand="main")
    more = () if shield is None else (replace(shield, equipped=True, in_hands=1, hand="off"),)
    ch = replace(Character(), items=(it,) + more, shield_grade="tower")
    r = rec.main_record(ch, "sword") or rec.default_record(ch, it)
    return av.attack(ch, r).to_hit


def tower():
    return _item("armor_shields", "rn_tower_shield", "shield")


@S.case("tower", "RULES: the tower shield gives -2 to attacks even when mastered: the shipped one and an own one that names no weapon", (-2, -2, 0))
def _():
    own = Item("shield", "own", kind="shield", shield_type="tower", hands=1, effects_off=(Effect("attack", -2),), effects_on=(Effect("attack", -2),))
    good = replace(own, effects_off=(Effect("attack", 1),), effects_on=())
    base = sword(replace(own, effects_off=(), effects_on=()))
    return sword(tower()) - base, sword(own) - base, sword(good) - base


@S.case("tower-old", "a shield taken with 2026.12.28.2 learns it; one the player changed stays", (True, True))
def _():
    old = replace(tower(), effects_off=(Effect("attack", -2),), effects_on=())
    mine = replace(old, effects_off=(Effect("attack", -1),))
    now = [ef.fill(replace(Character(), items=(x,)), "2026.12.28.2").items[0] for x in (old, mine)]
    return now[0].effects_off == tower().effects_off and now[0].effects_on == tower().effects_on, now[1].effects_off == mine.effects_off


def fight(*steps):
    ch = dispatch(replace(Character(), trauma=4), "start_combat").state
    for name, params in steps:
        ch = dispatch(ch, name, **params).state
    return dispatch(ch, "end_combat").state


@S.case("ot", "4 OT, 6 come, a light and a medium injury take 2 and 5: 6 of this fight", (6, 3))
def _():
    out = fight(("change_state", {"resource": "ot", "delta": 6}), ("add_injury", {"severity": "light"}), ("add_injury", {"severity": "medium"}))
    return out.fight_ot, out.trauma


@S.case("morale", "pressure -4 = morale -2 (half): the end says the number of the screen", -2)
def _():
    return fight(("set_morale", {"value": -4})).fight_morale


DAGGERS = ("rn_ritual_dagger", "nikola_ritual_dagger", "gacha_dagger", "me_dagger", "rn_dagger")


@S.case("daggers", "a dagger with a range is thrown without the group on the sheet: untrained -4; with the group (level 6) not", [(-4, 0)] * len(DAGGERS))
def _():
    from wp.model import attack_kind as akd
    from wp.model import weapon_props as wpr
    out = []
    for eid in DAGGERS:
        it = replace(_item("weapons", eid, "d"), equipped=True, in_hands=1, hand="main")
        got = []
        for level in (0, 6):
            ch = Character()
            ch = replace(ch, items=(it,), mechanics=replace(ch.mechanics, mid="ranniag"))
            if level:
                ch = dispatch(ch, "catalog_add", kind="weapon_groups", entry=entry("weapon_groups", "rn_thrown")).state
                ch = replace(ch, weapons=tuple(replace(w, weapon=replace(w.weapon, grades=level)) for w in ch.weapons))
            r = replace(rec.default_record(ch, it), group="rn_thrown")
            assert akd.kind(r, wpr.card(ch, it, "rn_thrown")) == akd.THROWN and it.range_ft == 10
            got.append(av.attack(ch, r).to_hit)
        out.append((got[0], got[1]))
    return out


@S.case("daggers-old", "a dagger already on a sheet learns the group", ("rn_light_blades", "rn_thrown"))
def _():
    it = replace(_item("weapons", "rn_ritual_dagger", "d"), groups=("rn_light_blades",))
    return ef.fill(replace(Character(), items=(it,)), "2026.12.28.2").items[0].groups


@S.case("heavy", "one short spear of two groups: the technique of Throwing takes the throw, whatever the spear is used with; an axe and a hammer the same",
        [True] * 4)
def _():
    from wp.model import maneuver_view as mv
    from wp.model import weapon_props as wpr
    out = []
    for levels in ({"rn_thrown": 6}, {"rn_spears": 6, "rn_thrown": 4}):
        out.append(_heavy(mv, levels, "rn_short_spear"))
    for eid, other in (("rn_hand_axe", "rn_axes"), ("rn_light_hammer", "rn_blunt")):
        ch, it = _hero({"rn_thrown": 4}, eid)
        r = replace(rec.default_record(ch, it), group=next(g for g in it.groups if g != "rn_thrown"))
        way = mv._the_way(ch, it, r, "thrown")
        out.append(way is not None and wpr.card(ch, it, way.group).attack_kind == "thrown" and mv._the_way(ch, it, r, "ranged") is None)
    return out


def _hero(levels, eid):
    it = replace(_item("weapons", eid, "w"), equipped=True, in_hands=1, hand="main")
    ch = Character()
    ch = replace(ch, mechanics=replace(ch.mechanics, mid="ranniag"), items=(it,), balance_bonus=60, balance_current=60)
    for gid, n in levels.items():
        ch = dispatch(ch, "catalog_add", kind="weapon_groups", entry=entry("weapon_groups", gid)).state
        ch = replace(ch, weapons=tuple(replace(w, weapon=replace(w.weapon, grades=n)) if w.gid == gid else w for w in ch.weapons))
    return ch, it


def _heavy(mv, levels, eid):
    from wp.app import attack_rows as ar
    from wp.app.session import Session
    s = Session(tempfile.mkdtemp(), tempfile.mkdtemp())
    s.new("Actor")
    s.character = _hero(levels, eid)[0]
    m = next(r for r in ar.rows(s) if r["id"].endswith("heavy_spear"))
    return bool(m["available"]) and m["rows"][0]["type"] == "thrown"


@S.case("choose", "a dagger offers the throw in its menu without the group on the sheet; taken in the hand it asks nothing", [(True, True, ())] * len(DAGGERS))
def _():
    from wp.app import style_pick
    from wp.app.session import Session
    out = []
    for eid in DAGGERS:
        s = Session(tempfile.mkdtemp(), tempfile.mkdtemp())
        s.new("Actor")
        s.character = _hero({}, eid)[0]
        got = style_pick.options(s, "w")
        out.append((any(g == "rn_thrown" and name and not now for g, name, now in got), any(now for _g, _n, now in got), style_pick.to_ask(s, "w")))
    return out


@S.case("price", "one rounding, up from half: 0.05 x 1.5 = 0.075 = 0.08; 0.35 x 1.5 = 0.525 = 0.53; 4 x 1.5 = 6; 0.15 stays", (0.08, 0.53, 6, 0.15, 0.95))
def _():
    from wp.commands import catalog_take_cmds as ct
    from wp.core import decimals as dc
    ch = dispatch(replace(Character(), coins=1), "set_money", value=0.945).state
    return ct.unchecked_price("items", entry("items", "rn_food_day")), ct.no_check(0.35), ct.no_check(4), dc.price(0.15), ch.coins


@S.case("bow", "the composite bow 4 + 3 a point without the check: the question says 6 and 4.5, for Str 2 it is 15 = 1.5 x (4 + 6)", ((4, 3), (6, 4.5), 15))
def _():
    from wp.app import weapon_words as ww
    from wp.commands import catalog_take_cmds as ct
    e = dict(entry("weapons", "rn_composite_longbow"), price_sp=4, price_per_str=3)
    return ww.prices(e), ww.prices(e, True), ct.unchecked_price("weapons", ww.with_strength(e, 2))


@S.case("standard", "the lines of the ten maneuvers add up to their number, with a thing and without", [])
def _():
    from wp.model import standard as std
    ch, _it = _hero({"rn_spears": 6}, "rn_short_spear")
    return [mid for mid in std.IDS for r in (None,) + tuple(std.armed(ch))
            if sum(x.value for x in std.lines(ch, mid, r)) != std.number(ch, mid, r)]


if __name__ == "__main__":
    sys.exit(S.run())
