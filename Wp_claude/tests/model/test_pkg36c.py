"""Package 36 P3: a race in the character (owner decision 15; RULES/races.md), rewritten in package 40 P3 (owner
decisions 3, 4: the race is a free name; race abilities come one by one or as a ready pack; the change-race rule is
retired). A test race "Testling" written as race abilities (race testling) and a race pack of the free ones: the
abilities carry the source race:testling, stat changes and HP are effects, priced abilities are bought (a chain),
a pack is one undo step, a catalog change never changes a taken copy.
Hero: every stat 10, hp rolls (8,), training 1000, default speed 20. Run: python Wp_claude/tests/model/test_pkg36c.py"""
import copy
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import session as sm  # noqa: E402
from wp.app import views as vw  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg36c")
TMP = tempfile.mkdtemp(prefix="wp_p36c_")
T = "testling"
ABILITIES = [
    {"id": "testling_stats", "race": T, "name": "Testling: stats",
     "effects": [{"target": "stat:str", "value": 2}, {"target": "stat:int", "value": -2}]},
    {"id": "testling_hp", "race": T, "name": "Testling: HP", "effects": [{"target": "hp_max", "value": 6}]},
    {"id": "testling_speed", "race": T, "name": "Testling: speed", "speed": 25},
    {"id": "testling_languages", "race": T, "name": "Testling: languages", "languages": ["Old tongue", "City"]},
    {"id": "testling_type", "race": T, "name": "Testling: type", "type_tags": ["humanoid"]},
    {"id": "keen", "race": T, "name": "Keen", "text": "+1 to saves.", "effects": [{"target": "save", "value": 1}],
     "quirks": [{"id": "oath", "name": "Oath", "text": "Keeps the oath."}],
     "statuses": [{"id": "rage", "name": "Rage", "effects": [{"target": "attack", "value": 2}]}]},
    {"id": "wings", "race": T, "name": "Wings", "price": 600,
     "effects": [{"target": "move:fly", "value": 20, "note": "average"}]},
    {"id": "better_wings", "race": T, "name": "Better wings", "price": 300, "needs": "wings",
     "effects": [{"target": "move:fly", "value": 20, "note": "good"}]}]
FREE = [a for a in ABILITIES if not a.get("price")]
PACK = {"id": T, "name": "Testling", "pack_kind": "race", "entries": ["race_abilities:" + a["id"] for a in FREE]}


def pack_params(abilities=None):
    return {"pack": PACK, "entries": [{"kind": "race_abilities", "entry": a} for a in (abilities or FREE)],
            "grants": []}


def ability(aid):
    return {"kind": "race_abilities", "entry": next(a for a in ABILITIES if a["id"] == aid), "grants": []}


def hero():
    return Character(training=1000)


def run(ch, *steps):
    for n, p in steps:
        ch = dispatch(ch, n, **p).state
    return ch


def ref(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "allowed"


TAKEN = run(hero(), ("pack_add", pack_params()))


def _take():
    c = TAKEN
    return ((dv.ability_current(c, "str"), dv.ability_current(c, "int")), dv.hp_pool(c).max, dv.speed(c),
            sorted(f.fid for f in c.feats), [(q.kid, q.source) for q in c.quirks],
            [(lg.name, lg.native) for lg in c.languages], c.statuses[0].active, c.abilities["str"].base, c.race_name,
            c.training)


S.case("r-take", "decision 15 / package 40: the Testling pack: Str 10 + 2 = 12, Int 8 (effects, the base stays 10); "
       "HP 8 + 6 = 14; speed 25; the free abilities taken, the priced ones not; the quirk with source race:testling; "
       "Old tongue native, City not; the status copied off; race name Testling; Add is free (1000)",
       ((12, 8), 14, 25, ["keen", "testling_hp", "testling_languages", "testling_speed", "testling_stats",
                          "testling_type"], [("oath", "race:testling")], [("Old tongue", True), ("City", False)],
        False, 10, "Testling", 1000))(_take)


def _buy():
    a = run(TAKEN, ("catalog_buy", ability("wings")))
    return (ref(lambda: dispatch(TAKEN, "catalog_buy", **ability("better_wings"))), a.training,
            [m[:3] for m in vw.VIEWS["sheet"](a)["moves"]],
            sorted(f.fid for f in a.feats if f.fid in ("keen", "wings", "better_wings")))


S.case("r-buy", "decision 9: a chain: better wings needs wings first (refused); wings for 600: training 1000 - 600 = "
       "400, fly 20 average", ("needs_ability", 400, [("fly", 20, "average")], ["keen", "wings"]))(_buy)


def _rename():
    c = run(TAKEN, ("catalog_buy", ability("wings")), ("set_race_name", {"name": "Other"}))
    return c.race_name, len(c.feats), c.training, [e.command for e in c.log][-1]


S.case("r-rename", "package 40 (decision 4): renaming the race keeps every ability and the training (no change-race "
       "removal any more); one journal line", ("Other", 7, 400, "set_race_name"))(_rename)


def _undo():
    d = tempfile.mkdtemp(dir=TMP)
    s = sm.Session(os.path.join(d, "ch"), os.path.join(d, "user"))
    s.new("Hero", hero())
    s.dispatch("pack_add", **pack_params())
    after = (s.character.race_name, len(s.character.feats))
    s.undo()
    return after, (s.character.race_name, len(s.character.feats), dv.ability_current(s.character, "str"))


S.case("r-undo", "package 40: a pack is one undo step: Testling, 6 abilities -> undo -> no name, none, Str 10",
       (("Testling", 6), ("", 0, 10)))(_undo)


def _snapshot():
    abilities = copy.deepcopy(ABILITIES)
    c = run(hero(), ("pack_add", pack_params([a for a in abilities if not a.get("price")])))
    abilities[0]["effects"][0]["value"] = 10           # the catalog changes later
    r = dispatch(c, "pack_add", **pack_params())
    return dv.ability_current(c, "str"), dv.ability_current(r.state, "str"), len(r.state.feats), r.info["skipped"]


S.case("r-snapshot", "decision 15: a later catalog change never changes the taken copy: Str stays 12; the pack added "
       "again skips the 6 abilities already held", (12, 12, 6, ("testling_stats", "testling_hp", "testling_speed",
                                                               "testling_languages", "testling_type", "keen")))(
    _snapshot)

if __name__ == "__main__":
    try:
        code = S.run()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
