"""Package 90: five characters for the crash test: a renegade, a wizard, a witch, a mechanic with Alpha, an empty sheet.
Run: python p90_heroes.py <folder>   writes <folder>/characters/<id>.json. build(id) -> the character. ASCII only."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("core", "model"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
from dataclasses import replace  # noqa: E402

import class_kit as k  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

import p92_heroes  # noqa: E402
import p93_heroes  # noqa: E402

HEROES = ("renegade", "wizard", "witch", "mechanic", "empty") + p92_heroes.HEROES + p93_heroes.HEROES
RACES = {"renegade": "skerde", "wizard": "moon_elf", "witch": "azana", "mechanic": "ragmal"}
PACKS = {"renegade": ("otstupnik_1",), "wizard": ("volshebnik_1", "volsh_bond_weapon", "volsh_school_evocation", "volsh_prof_1"),
         "witch": ("koldun_1", "koldun_pyro", "koldun_prof_1"), "mechanic": ("mekhanik_1", "mekhanik_prof_1")}
STATS = {"renegade": {"str": 16, "dex": 14, "con": 14}, "wizard": {"int": 18, "dex": 14}, "witch": {"cha": 16, "int": 16, "con": 14},
         "mechanic": {"int": 16, "dex": 14, "str": 12}}
ASKED = ("exo_armor", "exo_armor", "exo_shield", "exo_rockets", "alpha_fast", "art_strong", "doll_haste")


def entry(kind, eid):
    return next(e for e in cs.load_shipped(kind).entries if e["id"] == eid)


def add(ch, kind, *ids):
    for i in ids:
        ch = dispatch(ch, "catalog_add", kind=kind, entry=entry(kind, i)).state
    return ch


def build(hid):
    if hid in p92_heroes.HEROES:
        return p92_heroes.build(hid)
    if hid in p93_heroes.HEROES:
        return p93_heroes.build(hid)
    ch = Character()
    if hid == "empty":
        return ch
    ch = k.packed(k.hero(die=6, stats=STATS[hid], level=3, hp_rolls=(6, 4, 4)), RACES[hid], *PACKS[hid])
    if hid == "mechanic":
        for a in ASKED:
            e = k.ABILITIES.get("mekh_" + a)
            if e:
                ch = dispatch(ch, "catalog_add", kind="class_abilities", entry=e,
                              grants=[k.ABILITIES[b] for b in e.get("brings", ())]).state
    ch = add(ch, "weapons", "dagger", "longbow")
    ch = add(ch, "armor_shields", "leather")
    ch = add(ch, "spells", "haste", "fireball", "magic_missile") if hid in ("wizard", "witch") else ch
    ch = dispatch(ch, "add_experience", amount=1500).state
    ch = replace(ch, coins=5000) if hasattr(ch, "coins") else ch
    ch = dispatch(ch, "long_rest").state
    if hid == "mechanic":
        ch = dispatch(ch, "use_active", fid="mekh_alpha", aid="alpha").state
    return ch


def write(folder):
    d = os.path.join(folder, "characters")
    os.makedirs(d, exist_ok=True)
    for h in HEROES:
        cio.save(build(h), os.path.join(d, h + ".json"))


if __name__ == "__main__":
    write(sys.argv[1])
    for h_ in HEROES:
        c = build(h_)
        print(h_, "feats", len(c.feats), "items", len(c.items), "pools", len(c.pools), "creatures", len(c.creatures))
