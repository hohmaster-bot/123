"""Package 68 (owner 2026-12-16, Q467 / Q464 / L3 / L5): resources from sources, their places and actions, the player's
own counters, the staff reservoir of Clementine. EXPECTED from RULES/resources.md "Resources from sources":
- the reservoir of the staff: "maksimal'no v nej mozhet hranit'sya Uroven' Volshebnika ochkov magii", "Obmen
  magicheskoj energiej proizvoditsya odnim dejstviem" -> level 1 = max 1, mana 8 -> 7 and 0 -> 1, then back;
- narrative and monthly abilities are no combat resources (L3): the Class tab + a reminder line;
- above the maximum a transfer is refused (Q335); below 0 a counter is refused; above its maximum it stays.
Run: python Wp_claude/tests/model/test_pkg68a.py"""
import io
import json
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import journal_text as jt  # noqa: E402
from wp.app import pool_texts as pt  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.core.resource_types import PoolAction, PoolGrant, ResourcePool  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import pool_actions as pa  # noqa: E402
from wp.model import pool_view as pv  # noqa: E402
from wp.model import races, screen_view  # noqa: E402
from wp.model.character import Character, Feat, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg68a")
CLEM = os.path.join(HERE, "..", "characters", "clementine.json")
OLD = os.path.join(HERE, "..", "characters", "clementine_before_68.json")
TMP = tempfile.mkdtemp(prefix="wp_p68a_")
RES, GRAB = "volsh_reservoir", "volsh_mana_grab"


def run(ch, *steps):
    """Commands one after another; the last refusal as its reason."""
    for cmd, params in steps:
        try:
            ch = dispatch(ch, cmd, **params).state
        except CommandError as e:
            return e.reason
    return ch


def pools(ch):
    return [(p.pid, pv.current(ch, p), pv.max_of(ch, p)) for p in ch.pools]


def tr(key, **kw):
    return i18n.t(key, "ru", **kw)


def clem():
    return cio.load(CLEM)


# ------------------------------------------------------------------ D: the staff reservoir
def _state(ch):
    return ch.mana.current, pv.current(ch, next(p for p in ch.pools if p.pid == RES))


def _move():
    ch = clem()
    one = run(ch, ("pool_action", {"pid": RES, "action": "mana"}))
    back = run(one, ("pool_action", {"pid": RES, "action": "mana", "back": True}))
    return _state(ch), _state(one), _state(back)


S.case("transfer", "part D: Clementine, level 1: mana 8, reservoir 0 of 1; 1 in -> 7 and 1; 1 back -> 8 and 0",
       ((8, 0), (7, 1), (8, 0)))(_move)
S.case("transfer-over", "part D / Q335: a second point does not fit (max = the wizard level 1): refused, nothing lost",
       ("transfer_over_max", (7, 1)))(lambda: (
           lambda one: (run(one, ("pool_action", {"pid": RES, "action": "mana"})), _state(one)))(
               run(clem(), ("pool_action", {"pid": RES, "action": "mana"}))))
S.case("transfer-empty", "part D: nothing in the reservoir -> nothing to take back", "not_enough_need_have")(
    lambda: run(clem(), ("pool_action", {"pid": RES, "action": "mana", "back": True})))
S.case("transfer-no-mana", "part D: no mana -> nothing to put in", "not_enough_need_have")(
    lambda: run(clem(), ("set_value", {"resource": "mana", "value": 0}), ("pool_action", {"pid": RES, "action": "mana"})))


def _level3():
    """Level 3: the reservoir holds 3 (the wizard level); 2 units at once."""
    ch = replace(clem(), level=3)
    ch = run(ch, ("pool_action", {"pid": RES, "action": "mana", "n": 2}))
    info = pa.info(ch)[RES]["actions"][0]
    return _state(ch)[1], pv.max_of(ch, next(p for p in ch.pools if p.pid == RES)), info["possible"], info["possible_back"]


S.case("transfer-level3", "part D: wizard level 3 -> the reservoir holds 3; after 2 in, 1 more fits and 2 can go back",
       (2, 3, 1, 2))(_level3)


def _journal():
    ch = run(clem(), ("pool_action", {"pid": RES, "action": "mana"}))
    one = jt.text(ch.log[-1], "ru", ch)
    ch = run(ch, ("pool_action", {"pid": RES, "action": "mana", "back": True}))
    return one, jt.text(ch.log[-1], "ru", ch), len(ch.log) - len(clem().log)


S.case("journal", "part A2 / D: one Russian journal line per action, both sides named",
       (tr("journal.cmd.pool_action").split(":")[0] + ": \u0420\u0435\u0437\u0435\u0440\u0432\u0443\u0430\u0440 \u043c\u0430\u0433\u0438\u0438 \u2014 \u0412\u043b\u0438\u0442\u044c \u043c\u0430\u043d\u0443: \u041c\u0430\u043d\u0430 \u22121, \u0420\u0435\u0437\u0435\u0440\u0432\u0443\u0430\u0440 \u043c\u0430\u0433\u0438\u0438 +1",
        tr("journal.cmd.pool_action").split(":")[0] + ": \u0420\u0435\u0437\u0435\u0440\u0432\u0443\u0430\u0440 \u043c\u0430\u0433\u0438\u0438 \u2014 \u0412\u0435\u0440\u043d\u0443\u0442\u044c \u043c\u0430\u043d\u0443: \u0420\u0435\u0437\u0435\u0440\u0432\u0443\u0430\u0440 \u043c\u0430\u0433\u0438\u0438 \u22121, \u041c\u0430\u043d\u0430 +1",
        2))(_journal)


def _hover():
    ch = clem()
    info = pa.info(ch)[RES]
    lines = pt.hover_lines(tr, info)
    return info["origin"], info["actions"][0]["cost_actions"], any(info["origin"][0] in x for x in lines[:1]), len(lines)


S.case("hover", "part A3: the hover names where the resource is from (the staff ability), when it comes back and one "
       "line for both ways of the exchange (one action is a record)", (("\u0420\u0435\u0437\u0435\u0440\u0432\u0443\u0430\u0440 \u043c\u0430\u0433\u0438\u0438", "class"), 1, True, 3))(_hover)


# ------------------------------------------------------------------ A4: places
def _places():
    out = {}
    for e in cs.load_shipped("class_abilities").entries:
        for p in e.get("pools", ()):
            out.setdefault(p.get("where", "resources"), []).append((p["id"], bool(p.get("remind"))))
    return {k: sorted(v) for k, v in out.items()}


S.case("places", "part A4 (L3: narrative and monthly are no combat resources): the four monthly / operation pools of the "
       "book and the muse stand on the Class tab with a reminder; every other class pool in the resources",
       {"class_tab": [("volsh_muse_adoration", True), ("volsh_muse_mana", True), ("volsh_research_spell", True),
                      ("volsh_research_upgrade", True)],
        "resources": [(x, False) for x in ("eldri_hate", "exo_echo", "exo_mana", "hydro_waves", "otst_mana_grab",
                                           "pyro_passion", "tauma_barrier", "thanato_harvest", "unstable",
                                           "volsh_mana_grab", "volsh_reservoir")]})(_places)


def _book():
    e = next(e for e in cs.load_shipped("class_abilities").entries if e["id"] == "volsh_bond_book_1")
    ch = races.take_ability(Character(level=1), "", e, source="class:wizard")
    return ([p.where for p in ch.pools], [k for k, v in screen_view.reminders(ch) if k.startswith("reminder.pool")],
            [v for k, v in screen_view.reminders(ch) if k.startswith("reminder.pool")][0][1:])


S.case("reminder", "part A4: the book: two resources of the Class tab, two reminder lines (0 of 1)",
       (["class_tab", "class_tab"], ["reminder.pool", "reminder.pool"], (0, 1)))(_book)
S.case("order", "part A2: the order inside a group, equal = as taken", ["c", "a", "b"])(
    lambda: [p.pid for p in pv.ordered(Character(pools=(ResourcePool("a", "a", order=1), ResourcePool("b", "b", order=1),
                                                        ResourcePool("c", "c"))))])
S.case("bad-place", "part A2: an unknown place is refused", "not_allowed")(
    lambda: run(Character(), ("add_pool", {"name": "X", "max": 3, "where": "moon"})))


# ------------------------------------------------------------------ A: items, feats and statuses bring resources
GRANT = PoolGrant("charge", "Charge", max="level + 1", actions=(PoolAction("hit", kind="spend", amount=2),
                                                                PoolAction("rest", kind="restore", amount=2)))
ROD = Item(iid="rod", name="Rod", pools=(GRANT,))


def _item():
    ch = run(Character(level=2), ("add_entry", {"collection": "items", "record": ROD}))
    took = pools(ch)
    ch = run(ch, ("pool_action", {"pid": "charge", "action": "hit"}))
    spent = pools(ch)
    low = run(ch, ("pool_action", {"pid": "charge", "action": "hit"}))
    up = pools(run(ch, ("pool_action", {"pid": "charge", "action": "rest"}), ("pool_action", {"pid": "charge",
                                                                                           "action": "rest"})))
    return took, spent, low, up, pa.info(ch)["charge"]["origin"], pools(run(ch, ("remove_entry", {"collection": "items",
                                                                                               "oid": "rod"})))


# level 2: max 3, starts full; -2 -> 1; another 2 refused; +2 -> 3, again stays 3; gone with the rod
S.case("item", "part A2 / A3: an item brings a resource (full), spend 2, refused at 1, restore up to the max; the hover "
       "names the item; the resource goes with it",
       ([("charge", 3, 3)], [("charge", 1, 3)], "not_enough_need_have", [("charge", 3, 3)], ("Rod", "item"), []))(_item)


def _status():
    st = Status("Rage", "rage", active=False, pools=(PoolGrant("fury", "Fury", max=4, start=1),))
    ch = Character(statuses=(st,))
    on = run(ch, ("activate_status", {"sid": "rage"}))
    off = run(on, ("remove_status", {"sid": "rage"}))
    return pools(ch), pools(on), pools(off)


S.case("status", "part A2: a status brings its resource only while it is on; start 1 of 4",
       ([], [("fury", 1, 4)], []))(_status)


def _feat():
    f = Feat(fid="luck", title="Luck", pools=(PoolGrant("lucky", "Lucky", max=2, where="account"),))
    ch = run(Character(), ("add_entry", {"collection": "feats", "record": f}), ("adjust_value", {"resource": "pool:lucky",
                                                                                              "delta": -1}))
    edited = run(ch, ("edit_entry", {"collection": "feats", "oid": "luck",
                                     "pools": (replace(f.pools[0], max=5, name="Very lucky"),)}))
    if isinstance(edited, str):
        return edited
    return (ch.pools[0].where, pools(ch), pa.info(ch)["lucky"]["feat"], pools(edited), edited.pools[0].name,
            run(ch, ("remove_pool", {"pid": "lucky"})))


S.case("feat", "part A2: a feat brings a resource of the group Uchyot; an edit of the feat changes it and keeps the "
       "current value; it is removed only at its source", ("account", [("lucky", 1, 2)], "luck", [("lucky", 1, 5)],
                                                           "Very lucky", "pool_from_source"))(_feat)


def _race():
    a = {"id": "x", "name": "X", "pools": [{"id": "ki", "name": "Ki", "max": "level + 2", "start": "level",
                                            "where": "reminder"}]}
    ch = races.take_ability(Character(level=3), "elf", a)
    return pools(ch), ch.pools[0].where, pv.origin(ch, ch.pools[0]), [v for k, v in screen_view.reminders(ch)]


S.case("race", "part A2: a race ability brings a resource with its place and start (level 3: 3 of 5)",
       ([("ki", 3, 5)], "reminder", ("X", "race"), [("Ki", 3, 5)]))(_race)
S.case("catalog", "part A3: a catalog item declares its resource as data", ("gem", "Gem", "account", ("pour", "mana", "self", 2)))(
    lambda: (lambda g: (g.pid, g.name, g.where, (g.actions[0].aid, g.actions[0].source, g.actions[0].target,
                                                 g.actions[0].ratio)))(convert.item_from_entry({"id": "r", "name": "R", "pools": [
        {"id": "gem", "name": "Gem", "max": 5, "where": "account", "actions": [
            {"id": "pour", "kind": "transfer", "from": "mana", "to": "self", "ratio": 2}]}]}, "r").pools[0]))


def _ratio():
    act = PoolAction("pour", kind="transfer", source="mana", target="self", ratio=2, both_ways=True)
    one_way = replace(act, aid="only", both_ways=False)
    ch = Character(mana=Pool(7, 10), pools=(ResourcePool("gem", "Gem", 5, 0, actions=(act, one_way)),))
    can = pa.info(ch)["gem"]["actions"][0]["possible"]
    three = run(ch, ("pool_action", {"pid": "gem", "action": "pour", "n": 3}))
    back = run(three, ("pool_action", {"pid": "gem", "action": "pour", "n": 2, "back": True}))
    return (can, (three.mana.current, three.pools[0].current), (back.mana.current, back.pools[0].current),
            run(three, ("pool_action", {"pid": "gem", "action": "only", "back": True})),
            run(ch, ("pool_action", {"pid": "gem", "action": "nope"})))


# 2 mana = 1 gem: 7 mana -> 3 units (6 mana); back 2 gems = 4 mana: 1 + 4 = 5
S.case("ratio", "part A2: a transfer with the ratio 2:1 both ways; one-way and unknown actions are refused",
       (3, (1, 3), (5, 1), "pool_action_one_way", "no_pool_action"))(_ratio)


# ------------------------------------------------------------------ A3: old saves
def _migration():
    """A file written before package 68 (a copy kept as it was): no where / order / actions / counters in it."""
    with io.open(OLD, encoding="utf-8") as f:
        text = f.read()
    raw = json.loads(text)
    body = raw.get("character", raw)
    ch = cio.load(OLD)
    path = os.path.join(TMP, "again.json")
    cio.save(ch, path)
    return ("\"where\"" in text, "counters" in body, [(p.pid, p.where, p.current, p.actions) for p in ch.pools],
            ch.counters, bool(pa.info(ch)[RES]["actions"]), cio.load(path) == ch)


S.case("old-save", "part A3: an old save loads as it was: its resources stay in the resources with their values, no "
       "counters; the staff reservoir still gets its exchange (from the class data); save and load keep it",
       (False, False, [(GRAB, "resources", 1, None), (RES, "resources", 0, None)], (), True, True))(_migration)


def _roundtrip():
    ch = run(Character(), ("add_entry", {"collection": "items", "record": ROD}), ("add_counter", {"name": "Days", "value": 3,
                                                                                               "max": 9}))
    path = os.path.join(TMP, "round.json")
    cio.save(ch, path)
    back = cio.load(path)
    return back == ch, back.counters[0].max, back.items[0].pools[0].actions[0].amount


S.case("roundtrip", "parts A3 and B: grants, actions and counters are saved", (True, 9, 2))(_roundtrip)


# ------------------------------------------------------------------ B: own counters
def _counters():
    ch = run(Character(), ("add_counter", {"name": " Days ", "value": 3}), ("add_counter", {"name": "Clues", "max": 5}))
    ids = [c.cid for c in ch.counters]
    plus = run(ch, ("change_counter", {"cid": ids[1], "delta": 7}))
    low = run(ch, ("change_counter", {"cid": ids[1], "delta": -1}))
    named = run(ch, ("edit_counter", {"cid": ids[0], "name": "Nights"}), ("edit_counter", {"cid": ids[1], "max": None}))
    moved = run(ch, ("move_counter", {"cid": ids[1], "by": -1}))
    gone = run(ch, ("remove_counter", {"cid": ids[0]}))
    return ([(c.name, c.value, c.max) for c in ch.counters], plus.counters[1].value, low,
            [(c.name, c.max) for c in named.counters], [c.name for c in moved.counters],
            [c.name for c in gone.counters], run(ch, ("add_counter", {"name": " "})))


S.case("counters", "part B (Q464): create, change (above the max it stays, below 0 refused), rename, drop the maximum, "
       "move, delete; a counter needs a name",
       ([("Days", 3, None), ("Clues", 0, 5)], 7, "out_of_range", [("Nights", None), ("Clues", None)], ["Clues", "Days"],
        ["Clues"], "counter_needs_name"))(_counters)
S.case("counter-journal", "part B: the journal names the counter", "\u0421\u0447\u0451\u0442\u0447\u0438\u043a: Days +2 \u2192 5")(
    lambda: (lambda ch: jt.text(ch.log[-1], "ru", ch))(run(Character(), ("add_counter", {"name": "Days", "value": 3}),
                                                           ("change_counter", {"cid": "days", "delta": 2}))))

if __name__ == "__main__":
    sys.exit(S.run())
