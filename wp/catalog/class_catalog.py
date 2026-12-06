"""Class abilities as catalog entries (package 45, RULES/classes.md, owner D-C1 / D-C2).

Every class ability of levels 1-6 is its own catalog entry (kind class_abilities, one file per source in
wp/catalog/data/class_abilities/): the race ability fields (effects, triggers, usage, statuses, pools, rerolls, quirks,
grants_feats, needs, text) plus "class" (the class id), "level" (the class level that gives it), and for a choice
option "group" (approach, school, bond item, bond creature, secret), "pick" (how many of the group: a formula over the
level) and "min_level"; "numbers" are formula numbers the ability shows (the approach DC ...). Taken like a race
ability (wp/model/races.take_ability) with the source class:<class id>.
ability(entry) gives the ability dict the take code reads ("class" removed).
"""
import json

KIND = "class_abilities"
SOURCE = "class:"
CATALOG_ONLY = ("class",)


def source_of(cid):
    return SOURCE + cid


def ability(entry):
    d = json.loads(json.dumps(entry))
    for k in CATALOG_ONLY:
        d.pop(k, None)
    return d
