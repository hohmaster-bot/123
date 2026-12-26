"""Remove in the editor mode (package 40 P4, owner decision 5; RULES/catalog.md "Remove in the editor mode").

remove_taken(collection, oid): removes one taken ability (feat), item, status, quirk or training WITH everything it
brought: its own effects go with the record, and what taking it added (Feat.brought, package 40 P2: statuses,
pools, quirks, languages, granted feats, the base speed it replaced) is removed too (the base speed goes back to the
value it replaced). No training points are refunded (undo is the way to fix a mistake). The Session runs it only in
the editor mode (EDITOR_ONLY). One command: one journal line, one undo step.
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit

TAKEN = {"feats": "fid", "items": "iid", "statuses": "sid", "quirks": "kid", "trainings": "tid",
         "spells": "spid",             # package 42 P5: a taken spell (the Spells tab Remove)
         "skills": "name"}             # package 58 (GP24): a skill (the Skills tab Remove; no training refunded)
BROUGHT = {"maneuvers": "mid", "feats": "fid", "statuses": "sid", "pools": "pid", "quirks": "kid", "languages": "lid", "templates": "tid"}
BASE_SPEED = "base_speed"
EDITOR_ONLY = ("remove_taken",)


def _find(ch, collection, oid):
    key = (TAKEN if collection in TAKEN else BROUGHT)[collection]
    return next((r for r in getattr(ch, collection) if getattr(r, key) == oid), None)


def _without(ch, collection, oid):
    key = (TAKEN if collection in TAKEN else BROUGHT)[collection]
    new = replace(ch, **{collection: tuple(r for r in getattr(ch, collection) if getattr(r, key) != oid)})
    if collection == "items":          # the item's attack records go with it (as remove_item)
        from wp.commands.item_cmds import without_item
        new = without_item(ch, oid)
    if collection == "feats" and ch.active_stance == oid:
        new = replace(new, active_stance=None)
    return new


def _empty_branch(ch, rec, removed):
    """Package 89B: the base ability of a branch goes with the last talent of it (a class ability of no level that its
    talents need)."""
    base = rec.needs if rec.group else ""
    held = _find(ch, "feats", base) if base else None
    if held is None or held.class_level or held.group or any(f.needs == base for f in ch.feats):
        return ch
    return _remove(ch, "feats", base, removed)


def _remove(ch, collection, oid, removed):
    rec = _find(ch, collection, oid)
    if rec is None:
        return ch
    ch = _without(ch, collection, oid)
    removed.append("%s:%s" % (collection, oid))
    if collection == "feats":
        ch = _empty_branch(ch, rec, removed)
    for b in getattr(rec, "brought", ()):
        coll, _, x = b.partition(":")
        if coll == BASE_SPEED:
            ch = replace(ch, base_speed=int(x))
        elif coll in BROUGHT:
            ch = _remove(ch, coll, x, removed)
    return ch


@command
def remove_taken(ch, collection="", oid=""):
    if collection not in TAKEN:
        raise CommandError("only a taken ability, item, status, quirk or training is removed here", "not_allowed",
                           values=(collection,), allowed=tuple(TAKEN))
    if _find(ch, collection, oid) is None:
        raise CommandError("no %s %r" % (collection, oid), "not_found", values=(collection, oid))
    removed = []
    new = _remove(ch, collection, oid, removed)
    return commit(new, "remove_taken", "%s %s removed with %d" % (collection, oid, len(removed) - 1),
                  {"removed": tuple(removed)})
