"""Race abilities as catalog entries (package 39 P3, owner decision 4, D38; package 40; RULES/races.md).

Every race ability is its own catalog entry (kind race_abilities, in a file of the same source as its race module):
the ability fields, plus "race" (the race id) and, when the catalog id had to differ (one ability id in two races),
"ability_id" (the id the character gets). Package 40: the kind races is retired (a race is a free name; the race
packs of wp/catalog/packs.py list the abilities a race gives).
ability(entry) gives one race ability entry as the dict the race code reads (race and ability_id removed).
shipped() gives {race id: {"id", "abilities": [every ability dict of that race, file order]}} (tests and tools).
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


def shipped():
    out = {}
    for e in cs.load_shipped(KIND).entries:
        out.setdefault(e["race"], {"id": e["race"], "abilities": []})["abilities"].append(ability(e))
    return out
