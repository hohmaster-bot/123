"""Package 45 P1 (owner answers to the open questions): Q330 the example Strong is not a catalog item and a base buff is
never equipment; Q105 professionalism at most <character level> times; Q309 the race packs hold the priced traits.
Numbers by hand from the owner words and the data: Strong 10 base slots, +2 Str; professionalism 300 training;
Rahim Flight 600 + Good flight 300; Skerde Sea dweller 100 + Hold breath 100.
Hero: every stat 10, level 1, hit die roll 8, training 2000.
Run: python Wp_claude/tests/model/test_pkg45a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import race_packs as rp  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.model.class_types import ClassInfo  # noqa: E402

S = Suite("test_pkg45a")
STRONG = {"id": "strong", "name": "Strong", "base_slot_cost": 10, "base_buff": True,
          "effects_off": [{"target": "stat:str", "value": 2}]}


def hero(**kw):
    base = dict(hp_rolls=(8,), hp_current=8, spirit_current=5, training=2000)
    base.update(kw)
    return Character(**base)


def refused(ch, name, **kw):
    try:
        dispatch(ch, name, **kw)
    except CommandError as e:
        return e.reason
    return "allowed"


# ---------------------------------------------------------------- Q330: Strong is not a catalog item
def _strong_catalog():
    mine = [e["id"] for e in cs.load_shipped("items").entries if e.get("module") != "ranniag"]   # 85: the shops apart
    return "strong" in mine, len(mine)


# owner: "It is just an example and is not needed in the catalog": the shipped items 4 -> 3
S.case("q330-not-catalog", "Q330: the sample Strong is not in the shipped items (4 -> 3 entries; package 49: + the 10 Volshebnik tower base buffs = 13)", (False, 13))(
    _strong_catalog)


def _strong_take():
    ch = dispatch(hero(), "catalog_add", kind="items", entry=STRONG).state
    it = ch.items[0]
    return it.carried, it.equipped, dv.ability_current(ch, "str"), dv.base_view(ch)


# owner: "it occupies X base slots, e.g. 10. It gives the character a bonus, e.g. +2 Str, until this buff is removed":
# taken straight to the base (not carried, not worn); Str 10 + 2 = 12; base 10 of 5 (red, never refused)
S.case("q330-take-base", "Q330: a base buff taken from a catalog lies at the base: Str 12, base slots 10 of 5",
       (False, False, 12, (10, 5, True)))(_strong_take)


def _strong_equip():
    ch = dispatch(hero(), "catalog_add", kind="items", entry=dict(STRONG, hands=1, slot="neck")).state
    iid = ch.items[0].iid
    return refused(ch, "equip_item", iid=iid), refused(ch, "equip_hands", iid=iid)


# "A base buff is not an equipment item and needs no equipment slot; it takes base slots only"
S.case("q330-no-equip", "Q330: a base buff is never worn or held (both refused)",
       ("base_buff_not_equipment", "base_buff_not_equipment"))(_strong_equip)


def _removed():
    ch = dispatch(hero(), "catalog_add", kind="items", entry=STRONG).state
    gone = dispatch(ch, "remove_item", iid=ch.items[0].iid).state
    return dv.ability_current(gone, "str"), dv.base_view(gone)


# "until this buff is removed": removed -> Str 10, base 0 of 5
S.case("q330-removed", "Q330: removing the base buff ends the bonus: Str 10, base 0 of 5", (10, (0, 5, False)))(_removed)


# ---------------------------------------------------------------- Q105: professionalism at most <level> times
def _skilled(level):
    from wp.catalog import skills_catalog as sc
    cat = sc.load_default()
    return hero(level=level, skills=tuple(sc.make_skill(cat, s) for s in ("athletics", "stealth", "perception")))


def _prof_level3():
    ch = _skilled(3)
    for s in ("athletics", "stealth", "perception"):
        ch = dispatch(ch, "buy_professionalism", skills=(s,), class_skill_points=2).state
    return ch.professionalism, ch.training, refused(ch, "buy_professionalism", skills=(), class_skill_points=2)


# level 3: three purchases of 300: 2000 - 900 = 1100, count 3; a fourth -> refused (3 of 3)
S.case("q105-level3", "Q105: level 3 buys professionalism 3 times (2000 - 3 x 300 = 1100); the 4th is refused",
       (3, 1100, "professionalism_limit"))(_prof_level3)


def _prof_level1():
    ch = dispatch(_skilled(1), "buy_professionalism", skills=("athletics",), class_skill_points=2).state
    return ch.professionalism, refused(ch, "buy_professionalism", skills=("stealth",), class_skill_points=2)


S.case("q105-level1", "Q105: level 1: one purchase, the second refused", (1, "professionalism_limit"))(_prof_level1)


def _prof_own():
    ch = hero(level=2, class_id="k", class_info=ClassInfo("k", own_professionalism=True))
    a = dispatch(ch, "buy_professionalism").state
    b = dispatch(a, "buy_professionalism").state
    return a.professionalism, b.professionalism, b.training, refused(b, "buy_professionalism"), \
        refused(ch, "buy_professionalism", skills=("athletics",), class_skill_points=2)


# a class with its own professionalism (assumption Q333: the same 300, no skills): level 2 -> 2 purchases,
# 2000 - 600 = 1400; package 49 (owner: professionalism by number, "Warnings, never blocks ... the count would exceed
# the level"): the 3rd is allowed with a warning; skills given -> refused as before (class_own_professionalism)
S.case("q105-own", "Q105 / Q333: own class professionalism: 1, 2 purchases (1400 left), the 3rd warns (pkg 49); skills refused",
       (1, 2, 1400, "allowed", "class_own_professionalism"))(_prof_own)


# ---------------------------------------------------------------- Q309: race packs hold the priced traits
def _rahim_buy():
    ch = dispatch(hero(), "pack_buy", **rp.params("rahim")).state
    fids = {f.fid for f in ch.feats}
    return ch.training, "dragon_flight" in fids, "dragon_good_flight" in fids, \
        refused(hero(training=800), "pack_buy", **rp.params("rahim"))


# Buy of the Rahim pack pays Flight 600 + Good flight 300: 2000 - 900 = 1100; with 800 training refused
S.case("q309-rahim", "Q309: Buy of the Rahim pack pays 600 + 300 = 900 (2000 -> 1100) and takes both; 800 -> refused",
       (1100, True, True, "not_enough_training"))(_rahim_buy)


def _skerde():
    buy = dispatch(hero(), "pack_buy", **rp.params("skerde")).state
    add = dispatch(hero(), "pack_add", **rp.params("skerde")).state
    return buy.training, add.training, sorted(f.fid for f in add.feats if f.fid in ("sea_dweller", "hold_breath"))


# Skerde: 100 + 100 = 200 -> 1800; Add is free (2000) and takes both
S.case("q309-skerde", "Q309: Buy of the Skerde pack pays 100 + 100 (1800); Add takes both free (2000)",
       (1800, 2000, ["hold_breath", "sea_dweller"]))(_skerde)


def _mordon():
    p = rp.params("mordon")
    return [x["entry"]["id"] for x in p["entries"] if x["entry"]["id"].endswith("_buyout")
            or x["entry"].get("auto") is False]


S.case("q309-mordon", "Q309: the Mordon pack still holds no history and no buy-out", [])(_mordon)


def _old_flag():
    import json
    from wp.storage import character_io as cio
    data = json.loads(cio.dumps(replace(hero(), professionalism=2)))
    data.pop("app")          # package 80: a file made before the release
    data["character"].pop("professionalism", None)
    data["character"]["professionalism_bought"] = True        # a file saved before package 45
    return cio.loads(json.dumps(data)).professionalism, cio.loads(cio.dumps(replace(hero(), professionalism=2))).professionalism


# no migration (D1): the old flag is an unknown field, dropped on load (0); the new count survives save / load (2)
S.case("q105-file", "Q105: the count survives save / load (2); the old flag is dropped (0)", (0, 2))(_old_flag)

if __name__ == "__main__":
    sys.exit(S.run())
