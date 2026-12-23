"""Package 40 P4 (owner decision 5): Remove in the editor mode. remove_taken(collection, oid) removes a taken
ability, item, status, quirk or training WITH everything it brought (its effects, the granted feats, statuses,
pools, quirks, languages; the base speed it replaced comes back); no training refund; one undo step; the Session
runs it only in the editor mode. Numbers by hand from RULES (CMD = 10 + BAB 0 + Str 0 + Dex 0 = 10 for every stat
10; Toughness HP + max(3, level 1) = 3; comfort per fight: resources.md) and the race data (Wall of Bones Con +2,
CMD -4, comfort per fight 1 more off and at most 3). Hero: every stat 10, level 1, hit die 8, training 2000.
Run: python Wp_claude/tests/model/test_pkg40d.py"""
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
from wp.model import fight_comfort as fc  # noqa: E402
from wp.model import stats_view as sv  # noqa: E402
from wp.model.character import AttackRecord, Character, Item  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_pkg40d")
TMP = tempfile.mkdtemp(prefix="wp_p40d_")
AMULET = {"id": "amulet", "name": "Amulet", "kind": "misc", "slot": "neck", "effects_off": [{"target": "hp_max", "value": 5}]}


def hero(**kw):
    return Character(**dict(dict(training=2000), **kw))


def run(ch, name, **p):
    return dispatch(ch, name, **p).state


def numbers(ch):
    with rd.using(ch):
        return (dv.ability_current(ch, "con"), dv.hp_pool(ch).max, sv.cmd(ch).total, tuple(fc.gain(ch, m) for m in (2, 5)),
                sorted(f.fid for f in ch.feats), ch.training)


def wall():
    return run(hero(), "catalog_add", **rp.ability("wall_of_bones"))


# Wall: Con 12 (mod +1), HP 8 + 3 (Toughness) + 1 = 12, CMD 10 - 4 = 6, comfort 2 -> 0, 5 -> 3
# removed: Con 10, HP 8, CMD 10, comfort 2 -> 1, 5 -> 4 (the general rule), Toughness gone, training 2000
S.case("wall", "decision 5: remove Wall of Bones -> Toughness gone, CMD back to 10, comfort per fight back to the "
       "general rule; no refund (package 81: Wall of Bones no longer cuts comfort)", ((12, 12, 6, (1, 4), ["toughness", "wall_of_bones"], 2000),
                                   (10, 8, 10, (1, 4), [], 2000)))(
    lambda: (numbers(wall()), numbers(run(wall(), "remove_taken", collection="feats", oid="wall_of_bones"))))


def _bought():
    b = run(hero(), "catalog_buy", **rp.ability("dragon_flight"))
    r = run(b, "remove_taken", collection="feats", oid="dragon_flight")
    return b.training, r.training, [f.fid for f in r.feats]


S.case("no-refund", "decision 5: removing a bought ability (Flight 600) gives no training back: 2000 - 600 = 1400 "
       "stays 1400", (1400, 1400, []))(_bought)


def _item():
    c = run(hero(), "catalog_add", kind="items", entry=AMULET)
    iid = c.items[0].iid
    c = run(c, "equip_item", iid=iid)
    r = run(c, "remove_taken", collection="items", oid=iid)
    with rd.using(c):
        before = dv.hp_pool(c).max
    with rd.using(r):
        after = dv.hp_pool(r).max
    return before, after, r.items


# the amulet worn: HP +5 (tab "not activated"): 8 + 5 = 13; removed -> 8
S.case("item", "decision 5: remove an item -> its effects gone (HP 13 -> 8)", (13, 8, ()))(_item)


def _attacks():
    c = hero(items=(Item(iid="axe", name="Axe", kind="WEAPON"),),
             attacks=(AttackRecord(rid="axe_1", item="axe", group="axes"),))
    r = run(c, "remove_taken", collection="items", oid="axe")
    return len(c.attacks), r.attacks, r.items


S.case("item-attacks", "decision 5: an item's attack records go with it (as remove_item)", (1, (), ()))(_attacks)


def _brought():
    c = run(hero(), "pack_add", **rp.params("azana"))
    out = [len(c.pools), [s.sid for s in c.statuses], dv.speed(c)]
    c = run(c, "remove_taken", collection="feats", oid="dynamo")
    c = run(c, "remove_taken", collection="feats", oid="unkillable_monster")
    c = run(c, "remove_taken", collection="feats", oid="azana_speed")
    return tuple(out), (len(c.pools), [s.sid for s in c.statuses], dv.speed(c))


# Azana: the static pool (Dynamo), two statuses (Unkillable monster), speed 20 (Azana speed 20 = the default 20)
S.case("brought", "decision 5: removing an ability removes what it brought (Dynamo -> the static pool; Unkillable "
       "monster -> confused and the regeneration); the speed part -> the speed it replaced (20)",
       ((1, ["confused", "static_regeneration"], 20), (0, [], 20)))(_brought)


def _speed():
    c = run(hero(), "catalog_add", **rp.ability("mordon_speed"))
    return dv.speed(c), dv.speed(run(c, "remove_taken", collection="feats", oid="mordon_speed"))


S.case("speed", "Q308: 'Mordon: speed' 25 removed -> the base speed it replaced (20)", (25, 20))(_speed)


def _others():
    c = run(hero(), "catalog_add", **rp.ability("principledness"))
    c = run(c, "catalog_add", kind="trainings", entry=rp._GET("trainings", "ragmal_mana"))
    q = run(c, "remove_taken", collection="quirks", oid="maiden_principle")
    t = run(c, "remove_taken", collection="trainings", oid="ragmal_mana")
    return len(c.quirks), len(q.quirks), len(c.trainings), len(t.trainings), t.training


S.case("quirk-training", "decision 5: a quirk and a training are removed too (training points unchanged 2000)",
       (1, 0, 1, 0, 2000))(_others)


def ref(fn):
    try:
        fn()
    except CommandError as e:
        return e.reason
    return "allowed"


S.case("refusals", "only taken records; an unknown id refused", ("not_allowed", "not_found"))(
    lambda: (ref(lambda: run(hero(), "remove_taken", collection="pools", oid="x")),
             ref(lambda: run(hero(), "remove_taken", collection="feats", oid="x"))))


def _session():
    s = sm.Session(os.path.join(TMP, "s", "characters"), os.path.join(TMP, "s", "settings"))
    s.new("Hero", wall())
    outside = s.dispatch("remove_taken", collection="feats", oid="wall_of_bones").reason
    s.set_editor_mode(True)
    r = s.dispatch("remove_taken", collection="feats", oid="wall_of_bones")
    gone = numbers(s.character)
    s.undo()
    return outside, r.ok, gone[4], numbers(s.character) == numbers(wall()), s.character.log[-2].command


S.case("editor-undo", "decision 5: outside the editor mode refused; inside removed; undo restores all (Wall, "
       "Toughness, CMD, comfort)", ("editor_mode_needed", True, [], True, "remove_taken"))(_session)

if __name__ == "__main__":
    sys.exit(S.run())
