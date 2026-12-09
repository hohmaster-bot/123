"""Package 40 P3 (owner decisions 3, 4; D39): ready packs and the free race name. Numbers by hand from the data:
the Mordon pack = its 5 base parts + 6 free abilities = 11 (race_abilities/ranniag.json); Rahim Flight 600 training,
Good flight 300 (needs Flight). Hero: every stat 10, level 1, hit die roll 8, training 2000, default speed 20.
Run: python Wp_claude/tests/model/test_pkg40c.py"""
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import race_packs as rp  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import races  # noqa: E402
from wp.model import trainings as trn  # noqa: E402
from wp.model.character import Character, Feat  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg40c")
TMP = tempfile.mkdtemp(prefix="wp_p40c_")
OLD = os.path.join(HERE, "data", "saved_p38_mordon.json")      # saved in package 39 P3 with the old race data
MORDON = "\u041c\u043e\u0440\u0434\u043e\u043d"
FLY = {"id": "test_wings", "name": "Wings", "pack_kind": "race",
       "entries": ["race_abilities:rahim_speed", "race_abilities:dragon_flight", "race_abilities:dragon_good_flight"]}


def hero(**kw):
    return Character(**dict(dict(training=2000), **kw))


def fly_params():
    return dict(rp.params("rahim"), pack=FLY, entries=[{"kind": "race_abilities", "entry": rp.entry(a)} for a in
                                                       ("rahim_speed", "dragon_flight", "dragon_good_flight")])


def ref(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "allowed"


def stats(ch):
    with rd.using(ch):
        return tuple(dv.ability_current(ch, s) for s in ("str", "dex", "con", "int", "wis", "cha")), \
            dv.hp_pool(ch).max, dv.speed(ch)


# ---------------------------------------------------------------- Add / Buy a pack (decision 3)
def _add():
    c = dispatch(hero(), "pack_add", **rp.params("mordon")).state
    return len(c.feats), c.race_name, c.training, stats(c), {f.source for f in c.feats}


# Mordon: Int 10 - 2 = 8 (the six +2 are manual boxes, off); HP 8 + 8 = 16; speed 25
S.case("add-mordon", "decision 3: Add pack Mordon -> its 11 abilities, race name Mordon, training 2000 unchanged; "
       "Int 8, HP 16, speed 25", (11, MORDON, 2000, ((10, 10, 10, 8, 10, 10), 16, 25), {"race:mordon"}))(_add)


def _buy():
    r = dispatch(hero(), "pack_buy", **fly_params())
    c = r.state
    poor = ref(lambda: dispatch(hero(training=800), "pack_buy", **fly_params()))
    return c.training, sorted(f.fid for f in c.feats), r.info["cost"], c.race_name, poor


# 600 + 300 = 900 (the speed part has no price: free): 2000 - 900 = 1100; 800 < 900 -> refused, nothing added
S.case("buy-sum", "decision 3: Buy pays the sum of the priced entries 600 + 300 = 900: 2000 -> 1100 (the speed part "
       "free); with 800 refused", (1100, ["dragon_flight", "dragon_good_flight", "rahim_speed"], 900, "Wings",
                                   "not_enough_training"))(_buy)


def _buy_conditions():
    p = dict(fly_params(), entries=[{"kind": "race_abilities", "entry": rp.entry("dragon_good_flight")}])
    return ref(lambda: dispatch(hero(), "pack_buy", **p)), dispatch(hero(), "pack_add", **p).state.training


S.case("buy-needs", "decision 3: Buy checks each entry's conditions (Good flight needs Flight: refused); Add has none "
       "(free: 2000)", ("needs_ability", 2000))(_buy_conditions)


def _skip():
    c = dispatch(hero(), "pack_add", **rp.params("mordon")).state
    r = dispatch(c, "pack_add", **rp.params("mordon"))
    return len(r.info["skipped"]), len(r.state.feats)


S.case("skip-held", "an entry already held is skipped (the pack added twice: 11 skipped, still 11)", (11, 11))(_skip)
S.case("empty", "a pack without entries is refused", "pack_empty")(
    lambda: ref(lambda: dispatch(hero(), "pack_add", pack={"id": "x", "pack_kind": "race"}, entries=[])))


def _no_priced():
    from wp.catalog import store as cs
    bad, priced = [], []
    for pk in cs.load_shipped("packs").entries:
        if pk.get("pack_kind") != "race":
            continue
        for ref_ in pk["entries"]:
            e = next(x for x in cs.load_shipped("race_abilities").entries if x["id"] == ref_.split(":")[1])
            if e.get("auto") is False or e["race"] != pk["id"] or e["id"].endswith("_buyout"):
                bad.append(e["id"])
            elif int(e.get("price", 0) or 0):
                priced.append(e["id"])
    return bad, priced


# package 45 (owner, closes Q309): the race packs ALSO hold the priced traits of their race (Rahim Flight 600, Good
# flight 300; Skerde Sea dweller 100, Hold breath 100); still no buy-out and no Mordon history
S.case("no-priced", "decision 9 / Q309 (package 45): a race pack holds its race abilities and its priced traits (4), "
       "no buy-out, no Mordon history, all of its own race",
       ([], ["dragon_flight", "dragon_good_flight", "sea_dweller", "hold_breath"]))(_no_priced)


# ---------------------------------------------------------------- the race name (decision 4)
def _rename():
    c = dispatch(hero(), "pack_add", **rp.params("mordon")).state
    n = dispatch(c, "set_race_name", name="  Hill folk ").state
    return n.race_name, len(n.feats), stats(n) == stats(c), races.view(n)["name"], \
        ref(lambda: dispatch(c, "set_race_name", name="x" * 1000))


S.case("rename", "decision 4: renaming the race keeps the abilities and the numbers; the name is trimmed; too long "
       "refused", ("Hill folk", 11, True, "Hill folk", "name_too_long"))(_rename)


def _unlock():
    c = dispatch(hero(), "catalog_add", **rp.ability("magic_body")).state
    entry = {"id": "x", "unlock": "race:ragmal"}
    return trn.unlocked(hero(), entry)[0], trn.unlocked(c, entry)[0]


S.case("unlock-race", "a training unlocked by race:<id> is open with any ability of that race (no race list any more)",
       (False, True))(_unlock)


# ---------------------------------------------------------------- undo (Session)
def _undo():
    s = sm.Session(os.path.join(TMP, "u", "characters"), os.path.join(TMP, "u", "settings"))
    s.new("Hero", hero())
    out = []
    s.dispatch("pack_add", **rp.params("mordon"))
    s.dispatch("set_race_name", name="Hill folk")
    s.dispatch("pack_buy", **fly_params())
    out.append((s.character.race_name, s.character.training, len(s.character.feats)))
    for _ in range(3):
        s.undo()
        out.append((s.character.race_name, s.character.training, len(s.character.feats)))
    return out, [e.command for e in s.character.log]


S.case("undo", "every pack / name command is one undo step: Wings 1100 14 -> Hill folk 2000 11 -> Mordon -> empty",
       ([("Wings", 1100, 14), ("Hill folk", 2000, 11), (MORDON, 2000, 11), ("", 2000, 0)],
        ["pack_add", "set_race_name", "pack_buy", "undo", "undo", "undo"]))(_undo)


# ---------------------------------------------------------------- old characters (decision 4)
def _old():
    with io.open(OLD, encoding="utf-8") as f:
        ch = cio.loads(f.read())
    fresh = dispatch(hero(), "pack_add", **rp.params("mordon")).state
    for a in ("wall_of_bones", "goddess_of_humanity"):
        fresh = dispatch(fresh, "catalog_add", **rp.ability(a)).state
    return ch.race_name, races.view(ch)["name"], stats(ch) == stats(fresh), stats(ch), ch.training


# saved in package 39 (Mordon, Wall of Bones + Toughness, type 5): name = the race's name; Con 10 + 2 (Wall of Bones)
# = 12, Wis 10 + 2 (type 5) = 12, Int 8; HP 8 + 8 + 3 (Toughness at level 1) + 1 (Con mod) = 20; speed 25; the same
# as the abilities taken today
S.case("old-save", "decision 4: a package-39 character loads: its race name is its race (Mordon), the numbers are "
       "unchanged (Con 12, Int 8, Wis 12, HP 20, speed 25) and equal to the same abilities taken now",
       ("", MORDON, True, ((10, 10, 12, 8, 12, 10), 20, 25), 2000))(_old)

if __name__ == "__main__":
    sys.exit(S.run())
