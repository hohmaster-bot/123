"""Package 40 P2 (owner decisions 1, 2): the catalog holds single abilities only. The base of every race is split
into ability entries "<race>: <part>" (stats, HP, other effects, speed, languages, type) and every race status / pool
/ quirk lives on the ability that owns it, so an ability taken ALONE brings everything it needs. Numbers by hand from
RULES/races.md and the owner's race texts (Wp_claude/RACES_SOURCE.md). Hero: every stat 10, level 1, hit die roll 8
(HP 8), training 2000, default speed 20 ft (constants speed.base_ft).
Run: python Wp_claude/tests/model/test_pkg40b.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg40b")
AB = {e["id"]: json.loads(json.dumps(e)) for e in cs.load_shipped("race_abilities").entries}
RACES = {e["id"]: json.loads(json.dumps(e)) for e in cs.load_shipped("packs").entries}   # P3: races -> packs


def hero():
    return Character(training=2000)


def run(ch, *steps):
    for n, p in steps:
        ch = dispatch(ch, n, **p).state
    return ch


def add(ch, aid):
    return run(ch, ("catalog_add", {"kind": "race_abilities", "entry": AB[aid]}))


def status(ch, sid):
    return next(s for s in ch.statuses if s.sid == sid)


# ---------------------------------------------------------------- the data shape (decision 1)
def _race_fields():
    return sorted({k for r in RACES.values() if r.get("pack_kind") == "race" for k in r})


S.case("race-only-list", "decision 1: a race (package 40 P3: its race pack) is only its id, names, module and the "
       "list of its abilities", ["entries", "id", "module", "name", "name_en", "pack_kind"])(_race_fields)


SPEED_NAME = "\u041c\u043e\u0440\u0434\u043e\u043d: \u0441\u043a\u043e\u0440\u043e\u0441\u0442\u044c"   # Mordon: speed


def _parts(rid):
    return [a.split(":")[1] for a in RACES[rid]["entries"] if a.split(":")[1].startswith(rid + "_")]


# Mordon: stats (Int -2 and the six manual +2), HP +8, speed 25, languages (the text), type -> 5 parts
S.case("mordon-parts", "decision 1: Mordon base parts (5), named '<race>: <part>'",
       (["mordon_stats", "mordon_hp", "mordon_speed", "mordon_languages", "mordon_type"], SPEED_NAME, 25,
        "mordon"))(lambda: (_parts("mordon"), AB["mordon_speed"]["name"], AB["mordon_speed"]["speed"],
                            AB["mordon_speed"]["race"]))
# White maiden has no HP effect (4 parts); Ragmal mana +6 is its own part (no HP part)
S.case("part-count", "decision 1: White maiden 4 parts (no HP), Ragmal stats / mana / speed / languages / type",
       (4, ["ragmal_stats", "ragmal_mana", "ragmal_speed", "ragmal_languages", "ragmal_type"]))(
    lambda: (len(_parts("white_maiden")), _parts("ragmal")))


def _owners():
    out = {}
    for a in AB.values():
        for coll in ("statuses", "pools", "quirks"):
            for r in a.get(coll, ()):
                out["%s:%s:%s" % (a["race"], coll, r["id"])] = a["id"]
    return out


# decision 2, from the race texts: 12 records (Azana 3, maiden 1, moon elf 2, Rahim 1, silver elf 2, Ragmal 2,
# Ankalian 1), each on its owner
S.case("owners", "decision 2: every race status / pool / quirk sits on the ability that owns it (12 records)",
       {"azana:statuses:confused": "unkillable_monster", "azana:statuses:static_regeneration": "unkillable_monster",
        "azana:pools:static": "dynamo", "white_maiden:quirks:maiden_principle": "principledness",
        "moon_elf:statuses:dance_with_blades": "dance_with_blades_moon",
        "moon_elf:statuses:shadow_of_santerra": "shadow_of_santerra",
        "rahim:statuses:dragon_tail": "dragon_tail",
        "silver_elf:statuses:dance_with_blades": "dance_with_blades_silver",
        "silver_elf:statuses:eradication": "eradication_of_filth",
        "ragmal:statuses:heavy_swing": "heavy_swing", "ragmal:statuses:hunt_for_incarnations": "hunt_for_incarnations",
        "ankalian_survivor:statuses:adrenaline": "adrenaline"})(_owners)


# ---------------------------------------------------------------- an ability alone (decision 2)
def _dance():
    c = add(hero(), "dance_with_blades_moon")
    used = run(c, ("activate_status", {"sid": "dance_with_blades"}))
    fight = run(used, ("start_combat", {}))
    st = status(c, "dance_with_blades")
    return ([f.fid for f in c.feats], st.charges.current, status(used, "dance_with_blades").charges.current,
            status(fight, "dance_with_blades").charges.current, st.source, st.source_ref,
            c.feats[0].brought, c.training)


# Dance with blades alone: the feat + its status (1 charge, off); used -> 0; the next combat start -> 1
S.case("dance-alone", "decision 2: Dance with blades taken alone brings its status: 1 -> 0 -> 1 at the combat start; "
       "Add is free (2000)", (["dance_with_blades_moon"], 1, 0, 1, "race:moon_elf", "feat:dance_with_blades_moon",
                              ("statuses:dance_with_blades",), 2000))(_dance)


def _speed():
    c = add(hero(), "mordon_speed")
    return dv.speed(hero()), dv.speed(c), [f.fid for f in c.feats], c.feats[0].brought, c.statuses


# default 20 ft; "Mordon: speed" alone -> 25 ft, nothing else
S.case("speed-alone", "decision 1: the base ability 'Mordon: speed' alone gives the speed 25 (default 20)",
       (20, 25, ["mordon_speed"], ("base_speed:20",), ()))(_speed)


def _stats():
    c = add(hero(), "azana_stats")
    c = add(c, "azana_hp")
    return (dv.ability_current(c, "con"), dv.ability_current(c, "int"), dv.hp_pool(c).max, dv.speed(c),
            c.abilities["con"].base)


# Azana stats: Con 10 + 2 = 12, Int 10 - 2 = 8 (effects, base stays 10); HP: 8 + 12 + Con mod 1 = 21; speed default 20
S.case("stats-hp-alone", "decision 1: 'Azana: stats' + 'Azana: HP' alone: Con 12, Int 8, HP 8 + 12 + 1 = 21, speed 20",
       (12, 8, 21, 20, 10))(_stats)


def _pool():
    c = add(hero(), "dynamo")
    p = c.pools[0]
    return p.pid, p.max, p.source, c.feats[0].brought


S.case("pool-alone", "decision 2: Dynamo alone brings the static pool (max 10 * level)",
       ("static", "10 * level", "race:azana", ("pools:static",)))(_pool)


def _langs():
    c = add(hero(), "rahim_languages")
    return [(lg.name, lg.native) for lg in c.languages], c.feats[0].text


S.case("languages-alone", "decision 1: 'Rahim: languages' brings Draconic (native) and the race text",
       ([("Draconic", True)], "\u042f\u0437\u044b\u043a\u0438: \u0432\u044b\u0431\u0435\u0440\u0438\u0442\u0435 \u0434\u0432\u0430 \u044f\u0437\u044b\u043a\u0430 \u0440\u0435\u0433\u0438\u043e\u043d\u0430 (\u0434\u043e\u0431\u0430\u0432\u044c\u0442\u0435 \u0432\u0440\u0443\u0447\u043d\u0443\u044e)."))(_langs)


def _quirk():
    c = add(hero(), "principledness")
    return [(q.kid, q.source) for q in c.quirks]


S.case("quirk-alone", "decision 2: Principledness alone brings the maiden principle quirk",
       [("maiden_principle", "race:white_maiden")])(_quirk)


def _no_double():
    c = add(add(hero(), "dance_with_blades_moon"), "dance_with_blades_silver")
    return [s.sid for s in c.statuses], c.feats[1].brought


S.case("no-double", "an ability whose status id the character already has does not add it twice",
       (["dance_with_blades"], ()))(_no_double)

if __name__ == "__main__":
    sys.exit(S.run())
