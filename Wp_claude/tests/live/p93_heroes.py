"""Package 93 A6.1: four more characters for the random mouse: a Rejndzher of Ranniag with slots and an animal, a warrior with two weapon
groups of Ranniag, a full-blooded Tilahun, a hero with two creatures. build(id) -> the character (p90_heroes.build asks here). ASCII only."""
import p92_heroes  # noqa: F401 - the paths
import test_p88c as c

from wp.app import ui_data
from wp.catalog import store

HEROES = ("rn_ranger", "rn_warrior", "tilahun", "two_creatures")
THINGS = {"rn_ranger": ("rn_longbow", "rn_short_sword"), "rn_warrior": ("rn_longsword", "rn_light_crossbow", "rn_battle_axe"),
          "tilahun": ("gb_battle_axe", "longbow"), "two_creatures": ("rn_dagger", "rn_longspear")}
CREATURES = {"rn_ranger": ("sample_wolf",), "two_creatures": ("sample_wolf", "sample_elemental")}


def entry(kind, eid):
    return next(e for e in store.load_shipped(kind).entries if e["id"] == eid)


def take(s, kind, eid, **more):
    r = s.dispatch("catalog_add", **dict(ui_data.take_params(s, kind, eid), **more))
    assert r.ok, (kind, eid, r.reason, r.params)


def build(hid):
    rules = "godbound" if hid == "tilahun" else "ranniag"
    cls = "skaut" if hid == "rn_warrior" else "reindzher"
    d = c.draft(cls, 5, training=4000, scores=dict(str=16, dex=16, con=14, int=12, wis=16), rules=rules)
    if hid == "tilahun":
        d.set_template("family", "gb_tilahun", "full")
    s = c.played(d)
    if hid == "rn_ranger":
        have = {f.fid for f in s.character.feats}
        if "reind_spells" not in have:
            take(s, "class_abilities", "reind_spells")
    if hid == "rn_warrior":
        for g in ("rn_heavy_blades", "rn_crossbows"):
            take(s, "weapon_groups", g)
            for _i in range(4):
                s.dispatch("buy_weapon_grade", wid=g)
    for w in THINGS[hid]:
        take(s, "weapons", w)
        if w == THINGS[hid][0]:
            s.dispatch("equip_hands", iid=s.character.items[-1].iid)
    take(s, "armor_shields", "leather")
    for t in CREATURES.get(hid, ()):
        r = s.dispatch("summon_from_template", entry=entry("summon_templates", t))
        assert r.ok, (t, r.reason, r.params)
    for command, params in (("add_experience", dict(amount=1500)), ("edit_sheet", dict(training=3000)), ("long_rest", {})):
        r = s.dispatch(command, **params)
        assert r.ok, (hid, command, r.reason, r.params)
    return s.character
