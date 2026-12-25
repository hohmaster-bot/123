"""Package 87B B-0 b: what an ability promises comes by itself. A class brings its free feat ("Discard materials" of the
koldun), the northerner brings Endurance and Toughness, the meditation says its rule at both rests; a file of an older version
gets them too, once, and what the player removed does not come back. Run: python Wp_claude/tests/model/test_p87b_brings.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import views  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.storage import entry_fill  # noqa: E402

S = Suite("test_p87b_brings")
FEATS = [e for e in store.load_shipped("feats").entries]
OLD = "2026.12.24.6"


def take(kind, eid, ch=None):
    entry = next(e for e in store.load_shipped(kind).entries if e["id"] == eid)
    ch = ch or ck.hero(level=4)
    return dispatch(ch, "catalog_add", kind=kind, entry=entry, grants=FEATS).state


def gifts(ch):
    return [(f.fid, f.cost, f.held_by) for f in ch.feats if f.held_by.startswith("feat:")]


@S.case("koldun", "the feat comes free, held by the ability; the ability taken off takes it with it",
        ([("eschew_materials", 0, "feat:koldun_discard_materials")], []))
def _():
    ch = take("class_abilities", "koldun_discard_materials")
    gone = dispatch(ch, "remove_taken", collection="feats", oid="koldun_discard_materials").state
    return gifts(ch), [f.fid for f in gone.feats if f.fid == "eschew_materials"]


@S.case("northerner", "Endurance and Toughness: level 4 = +4 HP (max(3, 4)); one that is there already is not brought",
        (["endurance", "toughness"], 4, ["toughness"]))
def _():
    base = ck.hero(level=4)
    ch = take("race_abilities", "northerner", base)
    have = take("race_abilities", "northerner", take("feats", "endurance", base))
    hp = [views.VIEWS["resources"](c)["hp"]["max"] for c in (base, ch)]
    return [g[0] for g in gifts(ch)], hp[1] - hp[0], [g[0] for g in gifts(have)]


@S.case("old-file", "a file of the version before: the feats come while it is read, once; a file of today is not touched",
        (["endurance", "toughness"], True, True))
def _():
    ch = take("race_abilities", "northerner")
    bare = replace(ch, feats=tuple(replace(f, brought=(), text="Gets the feats Endurance and Toughness: take them from the "
                                           "feat catalog without paying (source race) and link the taken feats here (held by).")
                                   for f in ch.feats if not f.held_by))
    new = entry_fill.fill(bare, OLD)
    return [g[0] for g in gifts(new)], entry_fill.fill(new, OLD) == new, entry_fill.fill(bare, "2026.12.25.1") == bare


def latin(ch):
    words = [s.note for s in ch.statuses] + [e.note for s in ch.statuses for e in s.effects]
    return [w for w in words if any("a" <= c.lower() <= "z" for c in w)]


@S.case("status-words", "the statuses of the races spoke English on the screen: Russian now; a file of the version before learns the "
        "words of a status it already has; a note the player wrote stays", (True, [], "mine"))
def _():
    import json
    old = json.load(open(entry_fill.PATH, encoding="utf-8"))["changes"]["2026.12.25.1"]["hunt_for_incarnations"]
    ch = dispatch(ck.hero(level=4), "catalog_add", kind="race_abilities", entry=old, grants=FEATS).state
    new = entry_fill.fill(ch, OLD)
    own = replace(ch, statuses=tuple(replace(s, note="mine") for s in ch.statuses))
    return bool(latin(ch)), latin(new), entry_fill.fill(own, OLD).statuses[0].note


@S.case("meditation", "both rests say it: 4 hours, 3 BP; nothing is counted", (1, True, True))
def _():
    base = ck.hero(level=4)
    ch = take("race_abilities", "meditation", base)
    said = views.VIEWS["rest"](ch)["notes"]
    return len(said), "4 " in said[0][1] and " 3 " in said[0][1] and "{" not in said[0][1], views.VIEWS["rest"](base)["notes"] == ()


if __name__ == "__main__":
    sys.exit(S.run())
