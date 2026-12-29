"""A copy on the sheet follows its own catalog entry (package 99, ergo/ux3_prompt.txt stage 2; RULES/catalog.md "Own things"). One command,
one undo step; the weapon groups have their own way (wp/app/group_follow.py).

follow_entry(kind, entry, before, ...): the record is built from the entry as it was (before) and as it is now, and what differs goes
into the copy: a field the player changed by hand on the sheet stays (before = None: everything the entry says is taken again).
The STATE of the character is never touched: charges left, HP of the thing, its place, the picks, the notes, the price that was paid.
"""
import dataclasses
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core.damage import Pool

ITEMS, FEATS, SPELLS, STATUSES, TRAININGS = "items", "feats", "spells", "statuses", "trainings"
ITEM_KINDS = ("weapons", "armor_shields", "items")
ABILITIES = ("feats", "race_abilities", "class_abilities")
COLLECTION = dict({k: ITEMS for k in ITEM_KINDS}, **{k: FEATS for k in ABILITIES}, spells=SPELLS, statuses=STATUSES, trainings=TRAININGS)
KEY = {ITEMS: "iid", FEATS: "fid", SPELLS: "spid", STATUSES: "sid", TRAININGS: "tid"}
STATE = {
    ITEMS: ("iid", "equipped", "in_hands", "hand", "carried", "condition_tag", "quantity", "activated", "active_until", "qualified",
            "qualification_bought", "hp_current", "destroyed", "source", "org", "pouch", "requirements_met", "worn_slot", "continues",
            "unloaded", "hidden_techniques", "mana_missing"),
    FEATS: ("fid", "source", "cost", "condition_tag", "held_by", "held_kept", "brought", "choice", "choice_was", "group"),
    SPELLS: ("spid", "source", "cost", "upgrades", "cost_actions", "actions"),
    STATUSES: ("sid", "source", "source_ref", "active", "remaining", "attacks_used", "temp_hp_left", "cooldown_current", "hidden", "favorite",
               "standing", "stacks", "held_by", "held_kept", "rounds_lasted", "condition_tag", "own_source"),
    TRAININGS: ("tid", "units"),
}
MANEUVERS = "maneuvers"
BROUGHT = ((STATUSES, "sid"), (MANEUVERS, "mid"))      # what a feat or an ability puts on the sheet beside itself
INNER_KEYS = ("rrid", "nid", "aid", "tid", "pid")
LEFT = {"charges_current": "charges_max", "current": "max"}         # what is left -> its maximum


def _same_type(a, b):
    return dataclasses.is_dataclass(a) and type(a) is type(b)


def _left(now, new, name):
    """What is left stays; a full one stays full; never over the new maximum."""
    top = LEFT[name]
    have, was, most = getattr(now, name), getattr(now, top), getattr(new, top)
    return most if have == was else min(have, most)


def _value(now, old, new, force):
    if not force and old == new:
        return now
    if _same_type(now, new) and (isinstance(now, Pool) or any(hasattr(now, n) for n in LEFT)):
        return replace(new, **{n: _left(now, new, n) for n in LEFT if hasattr(now, n)},
                       **({"cooldown_current": now.cooldown_current} if hasattr(now, "cooldown_current") else {}))
    if not force and now != old:
        return now                             # the player's own hand
    if isinstance(new, tuple) and isinstance(now, tuple):
        return _rows(now, new)
    return new


def _rows(now, new):
    """Records with an id of their own keep what is left of them."""
    def key(x):
        return next((getattr(x, k) for k in INNER_KEYS if hasattr(x, k)), None)
    have = {key(x): x for x in now if key(x) is not None}
    return tuple(_value(have[key(x)], None, x, True) if key(x) in have and _same_type(have[key(x)], x) else x for x in new)


def _merged(coll, now, old, new):
    out = {}
    for f in dataclasses.fields(new):
        if f.name in STATE[coll]:
            continue
        v = _value(getattr(now, f.name), getattr(old, f.name) if old is not None else None, getattr(new, f.name), old is None)
        if v != getattr(now, f.name):
            out[f.name] = v
    return replace(now, **out) if out else now


def _made(kind, entry, more):
    """What taking the entry puts on an empty sheet."""
    from wp.commands import catalog_take_cmds as take
    from wp.model.character import Character
    return take.taken(Character(), kind, dict(entry), **{k: v for k, v in more.items() if k in ("levels", "statuses")})


def copies(ch, kind, eid):
    """The records of the sheet that were taken from this entry."""
    coll = COLLECTION.get(kind)
    if coll is None:
        return ()
    if coll == TRAININGS:
        return tuple(t for t in ch.trainings if t.tid == eid)
    if kind in ("race_abilities", "class_abilities"):
        head = kind.partition("_")[0] + ":"
        return tuple(f for f in ch.feats if f.source.startswith(head) and _is(f.fid, eid))
    return tuple(r for r in getattr(ch, coll) if r.source == "catalog:" + eid)


def _is(fid, eid):
    """The ability itself or its further copies (<id>_2)."""
    return fid == eid or fid.startswith(eid + "_") and fid[len(eid) + 1:].isdigit()


def _put(ch, coll, rows):
    """The changed records in their places."""
    k = KEY.get(coll, "mid")
    new = {getattr(r, k): r for r in rows}
    return replace(ch, **{coll: tuple(new.get(getattr(r, k), r) for r in getattr(ch, coll))})


def _brought(ch, feat, old, new):
    """The statuses and techniques of a feat follow it: changed, added, taken away."""
    names = list(feat.brought)
    for coll, k in BROUGHT:
        was = {getattr(r, k): r for r in getattr(old, coll)} if old is not None else {}
        now = {getattr(r, k): r for r in getattr(new, coll)}
        rows, mine = list(getattr(ch, coll)), {n.partition(":")[-1] for n in names if n.startswith(coll + ":")}
        gone = {i for i in mine if i not in now and (old is None or i in was)}
        rows = [r for r in rows if getattr(r, k) not in gone]
        names = [n for n in names if n.partition(":")[0] != coll or n.partition(":")[-1] not in gone]
        have = {getattr(r, k) for r in rows}
        for i, r in enumerate(rows):
            rid = getattr(r, k)
            if rid in now and rid in mine:
                rows[i] = _merged(STATUSES, r, was.get(rid), now[rid]) if coll == STATUSES else now[rid] if r == was.get(rid) or old is None else r
        for rid, r in now.items():
            if rid not in have and (old is None or rid not in was):
                rows.append(replace(r, source=feat.source) if hasattr(r, "source") and feat.source else r)
                names.append("%s:%s" % (coll, rid))
        if tuple(rows) != getattr(ch, coll):
            ch = replace(ch, **{coll: tuple(rows)})
    return ch if tuple(names) == feat.brought else _put(ch, FEATS, [replace(feat, brought=tuple(names))])


def followed(ch, kind, entry, before=None, **more):
    """The character with every copy of the entry brought up to it (the same one = nothing to do)."""
    from wp.commands import catalog_take_cmds as take
    coll, mine = COLLECTION.get(kind), copies(ch, kind, entry["id"])
    if not mine:
        return ch
    new = _made(kind, entry, more)
    old = _made(kind, before, more) if before else None
    b, a = getattr(new, coll)[-1 if kind in ITEM_KINDS else 0], None
    if old is not None:
        a = getattr(old, coll)[-1 if kind in ITEM_KINDS else 0]
    for r in mine:
        if coll == ITEMS:                      # the statuses it names are on the sheet under their own ids
            known = {s.source.partition(":")[-1]: s.sid for s in ch.statuses if s.source.startswith(take.CATALOG)}
            here = {s.sid for s in ch.statuses}
            named = lambda x: replace(x, **{n: known.get(getattr(x, n), getattr(x, n)) for n in ("on_use_status", "aftermath")      # noqa: E731
                                            if getattr(x, n) not in here})
            fresh = _merged(coll, r, named(a) if a is not None else None, named(b))
        else:
            fresh = _merged(coll, r, a, b)
        ch = _put(ch, coll, [fresh]) if fresh != r else ch
        if coll == ITEMS and more.get("statuses"):
            missing = [s for s in more["statuses"] if s["id"] not in {x.sid for x in ch.statuses} | {
                x.source.partition(":")[-1] for x in ch.statuses if x.source.startswith(take.CATALOG)}]
            if missing:
                from wp.catalog import convert
                ch = replace(ch, statuses=ch.statuses + tuple(convert.status_from_entry(s, s["id"]) for s in missing))
        if coll == FEATS:
            ch = _brought(ch, next(f for f in ch.feats if f.fid == r.fid), old, new)
    return ch


@command
def follow_entry(ch, kind="", entry=None, before=None, levels=None, statuses=()):
    """The copies of an own entry on this sheet as the entry is now; before = the entry as it was (None: take everything again)."""
    if kind not in COLLECTION or not isinstance(entry, dict) or not entry.get("id"):
        raise CommandError("nothing on a sheet follows %s" % (kind,), "kind_not_taken", values=(kind,))
    try:
        new = followed(ch, kind, entry, before, levels=levels, statuses=statuses)
    except (KeyError, ValueError, TypeError, AttributeError) as e:
        raise CommandError("bad entry %s: %s" % (entry["id"], e), "bad_entry", values=(entry.get("name") or entry["id"],))
    return commit(new, "follow_entry", "%s follows its entry" % entry.get("name", entry["id"]), {"name": entry.get("name", entry["id"])})
