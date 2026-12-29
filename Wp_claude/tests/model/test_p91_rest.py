"""Package 91, point 2. Owner, 2026-12-25 20:18: the long rest restores all resources (Q616, Q612; RULES/rest.md).
A resource that is spent comes back; a counter collected from 0 and what a text ties to a month or a session stays.
Numbers by hand from the cards below and from the class texts.
Run: python Wp_claude/tests/model/test_p91_rest.py"""
import glob
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

from _runner import Suite  # noqa: E402
import class_kit as k  # noqa: E402

from wp.commands import dispatch  # noqa: E402
from wp.core.effects import INFINITE, SHORT_REST, TICKS, Status  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.model.maneuver_records import Usage  # noqa: E402
from wp.storage import entry_fill  # noqa: E402

S = Suite("test_p91_rest")
ROOT = os.path.join(HERE, "..", "..", "..")
WOLF = {"name": "Wolf", "tier": "companion", "hp_max": "13", "balance": "4"}
HAWK = {"name": "Hawk", "tier": "simple", "hp_max": "4"}

# Every shipped pool / charge that a long rest does NOT fill, with the reason read in its text. A new entry that is not
# here fails the test: read its text first. month / session / cycle / combat / day = the text names the moment;
# counter = collected from 0; stock = filled by a press the text describes; supply = a thing that is used up.
STAYS = {
    "koldun_geo_armor": "counter", "life_among_horrors": "combat",
    "koldun_tauma_barrier": "counter", "koldun_exo_charge": "combat", "koldun_exo_echo": "counter",
    "koldun_pyro_passion": "counter", "koldun_hydro_waves": "counter", "koldun_thanato_harvest": "counter",
    "koldun_eldri_hate": "counter", "volsh_bond_book_1": "month", "volsh_bond_book_2": "combat",
    "volsh_bond_staff_1": "stock", "volsh_bond_staff_2": "session", "volsh_muse_2": "month", "volsh_muse_3": "month",
    "reind_focus": "session", "reind_foe": "counter", "reind_second_foe": "counter", "skaut_pace": "counter",      # package 88
    "otst_unstable": "day", "mekh_exo_barrier": "counter", "mekh_storage": "stock", "volsh_tower_gold": "session",
    "mordo_holy_symbol": "cycle", "mordo_pilgrim": "month", "mordo_art_books": "month", "nikola_perfume": "supply",
    "maleficus_thread": "cycle", "dance_with_blades_moon": "combat", "dance_with_blades_silver": "combat", "parting_shot": "combat",      # queue task 60: "once an encounter"
   
    "goddess_of_humanity": "combat", "return_to_zero": "session", "me_liquescit": "counter", "ninia_agit": "counter",
    "gb_alazar": "combat", "gb_glorificants": "combat", "gb_invidiants": "combat", "gb_pavians": "combat", "gb_surcessants": "cycle"}


def rules_of(x):
    """Every restore / recharge word under one shipped entry; a pool without the word is by hand."""
    if isinstance(x, dict):
        for p in x.get("pools") or ():
            if isinstance(p, dict):
                yield p.get("restore", "manual")
        if isinstance(x.get("usage"), dict):
            yield x["usage"].get("recharge", "manual")
        if isinstance(x.get("recharge"), str) and "charges" in x:
            yield x["recharge"]
        for v in x.values():
            yield from rules_of(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from rules_of(v)


@S.case("table", "every shipped pool or charge the long rest does not fill stands in the table with its reason, and no other", ([], []))
def _():
    found = set()
    for f in glob.glob(os.path.join(ROOT, "wp", "catalog", "data", "**", "*.json"), recursive=True):
        data = json.load(io.open(f, encoding="utf-8"))
        for e in (data.get("entries") if isinstance(data, dict) else None) or ():
            if isinstance(e, dict) and set(rules_of(e)) - {"long_rest", "short_rest"}:
                found.add(e["id"])
    return sorted(found - set(STAYS)), sorted(set(STAYS) - found)


@S.case("fuel", "a Mekhanik of level 3 (7 fuel) spent all: full after the rest; the charges of the barrier burn with it",
        ((0, 7), (7, 7), False))
def _():
    ch = k.packed(k.hero(die=6, stats={"int": 16, "dex": 14}), "mekhanik_1")
    ch = replace(ch, level=3)
    for a in ("exo_barrier",):
        e = k.ABILITIES["mekh_" + a]
        ch = dispatch(ch, "catalog_add", kind="class_abilities", entry=e, grants=[k.ABILITIES[b] for b in e.get("brings", ())]).state
    ch = replace(ch, pools=tuple(replace(p, current=p.current if p.pid != "mekh_fuel" else 7) for p in ch.pools))
    ch = dispatch(ch, "use_active", fid="mekh_exo", aid="exo").state
    ch = dispatch(ch, "use_active", fid="mekh_exo_barrier", aid="barrier").state
    ch = replace(ch, pools=tuple(replace(p, current=0) if p.pid == "mekh_fuel" else p for p in ch.pools))
    new = dispatch(ch, "long_rest").state
    return k.pool(ch, "mekh_fuel"), k.pool(new, "mekh_fuel"), any(s.sid == "mekh_barrier" and s.active for s in new.statuses)


@S.case("old file", "a Mekhanik of a file made before learns it too", "long_rest")
def _():
    ch = k.packed(k.hero(die=6, stats={"int": 16}), "mekhanik_1")
    ch = replace(ch, pools=tuple(replace(p, restore="manual") for p in ch.pools))
    return next(p.restore for p in entry_fill.fill(ch, "2026.12.25.5").pools if p.pid == "mekh_fuel")


def made(*cards):
    ch = Character()
    for c in cards:
        ch = dispatch(ch, "create_creature", fields=dict(c)).state
    return ch


def hurt(ch, hp):
    from wp.model.character import Feat
    howl = Feat("Howl", "howl", usage=Usage(3, 0, "long_rest"))
    once = Feat("Once", "once", usage=Usage(1, 0, "manual"))
    slow, song, mark = (Status(n, n, duration=d) for n, d in (("slow", TICKS), ("song", SHORT_REST), ("mark", INFINITE)))
    ch = replace(ch, creatures=tuple(replace(c, hp_current=hp, balance_current=0, actions_used=2, feats=(howl, once)) for c in ch.creatures))
    for s in (slow, song, mark):
        ch = dispatch(ch, "creature_add_status", cid="cr1", status=s, **({"ticks": 9} if s is slow else {})).state
    return ch


def look(ch, n=0):
    c = ch.creatures[n]
    return c.hp_current, c.balance_current, c.actions_used, tuple(f.usage.charges_current for f in c.feats), \
        tuple(s.name for s in c.statuses if s.active)


@S.case("companion", "5 of 13 HP: whole, balance 4, the howl 3 of 3, by hand stays; rounds and 'until a rest' end, the mark stays",
        ((5, 0, 2, (0, 0), ("slow", "song", "mark")), (13, 4, 0, (3, 0), ("mark",)), (13, 4, 0, (3, 0), ("mark",))))
def _():
    ch = hurt(made(WOLF), 5)
    return look(ch), look(dispatch(ch, "long_rest").state), look(dispatch(hurt(made(WOLF), -6), "long_rest").state)


@S.case("summoned", "a simple one that is still there is whole; a destroyed one stays destroyed; more HP than the most stays",
        (4, -1, 9))
def _():
    return tuple(dispatch(hurt(made(HAWK), hp), "long_rest").state.creatures[0].hp_current for hp in (2, -1, 9))


@S.case("undo", "one press, one undo: the creature is hurt again", (13, 5))
def _():
    from wp.app.session import Session
    s = Session(tempfile.mkdtemp(prefix="wp_p91_"), tempfile.mkdtemp(prefix="wp_p91_"))
    s.character = hurt(made(WOLF), 5)
    s.dispatch("long_rest")
    after = s.character.creatures[0].hp_current
    s.undo()
    return after, s.character.creatures[0].hp_current


if __name__ == "__main__":
    sys.exit(S.run())
