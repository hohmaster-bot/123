"""Race entries with their abilities by reference (package 39 P3, owner decision 4, D38; RULES/races.md "Package 39").

Every race ability is its own catalog entry (kind race_abilities, in a file of the same source as its race): the
ability fields as they were, plus "race" (the race id) and, when the catalog id had to differ (one ability id in two
races), "ability_id" (the id the character gets). A race entry lists its abilities by reference: a catalog id (text);
an ability written inline (a dict, e.g. in an older user race file) still works.
resolve(race, abilities) gives the race entry as the race code always read it (the abilities as dicts), so taking and
changing a race, the snapshot (Character.race_info) and the Race tab work unchanged; a missing reference is left out.
ability(entry) gives one race ability entry as the dict the race code reads (race and ability_id removed).
"""
import json

from wp.catalog import store as cs

KIND = "race_abilities"
CATALOG_ONLY = ("race", "ability_id")


def plain(e):
    return json.loads(json.dumps(e))


def ability(entry):
    d = plain(entry)
    aid = d.pop("ability_id", None) or d["id"]
    for k in CATALOG_ONLY:
        d.pop(k, None)
    d["id"] = aid
    return d


def resolve(race, abilities):
    """race: a race entry; abilities: {catalog id: race ability entry}."""
    out = plain(race)
    found = []
    for a in out.get("abilities", ()):
        if isinstance(a, str):
            if a in abilities:
                found.append(ability(abilities[a]))
        else:
            found.append(a)
    if "abilities" in out:
        out["abilities"] = found
    return out


def by_id(layers):
    return {e["id"]: e for e, _layer in cs.merged(layers)}


def shipped():
    """{race id: resolved race entry} of the shipped files (tests and tools)."""
    abilities = {e["id"]: e for e in cs.load_shipped(KIND).entries}
    return {e["id"]: resolve(e, abilities) for e in cs.load_shipped("races").entries}
