"""Weapon mastery commands (package 78; RULES/weapons.md "Training any group", "Ways of use", "Bonuses by tier").

ensure_node - a group (or a named weapon) that is not on the sheet comes there at level 0, its parents too. The caller
    passes the catalog entries: commands do not read catalogs.
set_mastery / remove_mastery - the sheet editor: the level of a group for free, a group taken off (editor mode only).
set_mastery_pick - the bonus of one slot ("" = clear); wpn.validate_picks is the only rule. Changing or clearing a
    filled slot is editor only (needs_editor, the Session asks it).
set_weapon_use - which way a weapon is used; kept in its main attack record.
"""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core import weapons as wpn
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model import records as rec
from wp.model.character import AttackRecord, WeaponEntry
from wp.rules_data import rules as rd

EDITOR_ONLY = ("set_mastery", "remove_mastery")
REMIND_PICK = "mastery.remind_pick"
AUTO = ""
KIND_SCALE = rd.ref("weapons.kind_scale")             # a variety: twice the price of one named weapon (weapons.md)


def needs_editor(ch, command_name, params):
    """A filled slot is changed or cleared only in the editor mode."""
    if command_name != "set_mastery_pick" or ch is None:
        return False
    n = mst.node(ch, str(params.get("wid", "")))
    return n is not None and any(str(p.slot) == str(params.get("slot", 0)) for p in n.picks)


def _whole(v):
    try:
        return int(v)
    except (TypeError, ValueError, OverflowError):
        raise CommandError("a whole number expected: %r" % (v,), "bad_amount", values=(str(v),))


def _refuse(wid):
    raise CommandError("no weapon %r" % (wid,), "no_weapon", values=(wid,))


def _add_parents(ch, parents):
    have = {e.weapon.name for e in ch.weapons}
    new = []
    for entry in parents or ():
        if isinstance(entry, dict) and entry.get("id") and entry["id"] not in have:
            have.add(entry["id"])
            new.append(mst.node_from_entry(entry))
    return replace(ch, weapons=ch.weapons + tuple(new)) if new else ch


def ensure_node(ch, wid, entry=None, parents=()):
    """The character with the node on the sheet (level 0 when it is new)."""
    if mst.node(ch, wid) is not None:
        return _add_parents(ch, parents)
    if mst.way_group(wid):
        return _way_node(ch, wid, entry, parents)
    if mst.is_named(wid):
        it = next((x for x in ch.items if x.iid == mst.named_iid(wid)), None)
        if it is None or not mst.can_be_named(it):
            _refuse(wid)
        ch = _add_parents(ch, parents)
        nodes = [mst.node(ch, g) for g in it.groups]
        difficulty = min([n.weapon.difficulty for n in nodes if n is not None] or [1])
        node = WeaponEntry(wpn.Weapon(name=wid, scale=1, difficulty=difficulty, parents=tuple(it.groups)), title=it.name)
    else:
        if not isinstance(entry, dict) or entry.get("id") != wid:
            _refuse(wid)
        ch = _add_parents(ch, parents)
        try:
            node = mst.node_from_entry(entry)
        except (TypeError, ValueError, KeyError, OverflowError):
            _refuse(wid)
        if mst.node(ch, wid) is not None:
            return ch
    return replace(ch, weapons=ch.weapons + (node,))


def _way_node(ch, wid, entry, parents):
    """Package 102, A12 (RULES/weapons.md "A weapon is learned inside one group"): a weapon by its name (scale 1), the bare hand (scale 1) or a
    kind (scale 2) in ONE group, its only parent; the group comes to the sheet at level 0."""
    key, gid = mst.way_key(wid), mst.way_group(wid)
    ch = _add_parents(ch, parents)
    base = mst.node(ch, gid)
    if base is None or base.weapon.basic:
        _refuse(wid)
    title, scale = str((entry or {}).get("name", "")), 1
    if key.startswith(mst.KIND):
        scale = int(KIND_SCALE)
    elif key != mst.FIST:
        it = next((x for x in ch.items if x.iid == mst.named_iid(wid)), None)
        if it is None or itm.unarmed(it) or gid not in mst.groups(ch, it):
            _refuse(wid)
        title = it.name
    elif gid not in mst.fist_groups(ch):
        _refuse(wid)
    node = WeaponEntry(wpn.Weapon(name=wid, scale=scale, difficulty=base.weapon.difficulty, parents=(gid,)), title=title)
    return replace(ch, weapons=ch.weapons + (node,))


def _set_node(ch, node):
    return replace(ch, weapons=tuple(node if e.weapon.name == node.weapon.name else e for e in ch.weapons))


def _kept(ch, wid):
    """The picks of a node that still stand at its level (the lowest slots first, each checked by the rule; a named
    weapon beside what it takes from its group)."""
    level, out = mst.level(ch, wid), []
    for p in sorted(mst.node(ch, wid).picks, key=lambda q: q.slot):
        try:
            wpn.validate_picks(level, mst.with_taken(ch, wid, out + [p]))
        except wpn.PickError:
            continue
        out.append(p)
    return tuple(out)


@command
def set_mastery(ch, wid="", grades=None, basics=None, entry=None, parents=()):
    """The sheet editor: add a node and / or set its bought grades and combat basics, nothing is paid."""
    ch2 = ensure_node(ch, wid, entry, parents)
    n = mst.node(ch2, wid)
    g = n.weapon.grades if grades is None else _whole(grades)
    if not 0 <= g <= wpn.MAX_LEVEL:
        raise CommandError("grades 0..%d" % wpn.MAX_LEVEL, "mastery_grades_range", values=(wpn.MAX_LEVEL,))
    b = n.weapon.basics if basics is None else bool(basics)
    new = _set_node(ch2, replace(n, weapon=replace(n.weapon, grades=g, basics=b)))
    level = mst.level(new, wid)
    for e in new.weapons:                    # basics of a parent move the level of its children too
        new = _set_node(new, replace(mst.node(new, e.weapon.name), picks=_kept(new, e.weapon.name)))
    return commit(new, "set_mastery", "%s set to level %d" % (wid, level), {"name": mst.stored_title(new, wid)})


@command
def remove_mastery(ch, wid=""):
    """The sheet editor: take a node off."""
    if mst.node(ch, wid) is None:
        _refuse(wid)
    name = mst.stored_title(ch, wid)
    new = replace(ch, weapons=tuple(e for e in ch.weapons if e.weapon.name != wid))
    return commit(new, "remove_mastery", "%s removed" % wid, {"name": name})


def _read_again(n, entry):
    """The node with what the entry says now; grades, picks and prices stay."""
    fresh = mst.node_from_entry(entry)
    return replace(n, title=fresh.title or n.title, style=fresh.style, maneuvers=fresh.maneuvers,
                   stances=fresh.stances, pools=fresh.pools, lines=fresh.lines, stance_only=fresh.stance_only,
                   arms=fresh.arms)


@command
def follow_groups(ch, entries=()):
    """Package 84: every group of the sheet with an entry here reads what it brings again, one journal line. An entry
    that cannot be read leaves its group as it was."""
    weapons, names = [], []
    for n in ch.weapons:
        entry = next((e for e in entries if e.get("id") == n.weapon.name), None)
        if entry is not None:
            try:
                new = _read_again(n, entry)
            except (TypeError, ValueError, KeyError, OverflowError):
                new = n
            if new != n:
                names.append(new.title or n.weapon.name)
                n = new
        weapons.append(n)
    new = replace(ch, weapons=tuple(weapons)) if names else ch
    return commit(new, "follow_groups", ", ".join(names), {"name": ", ".join(names)})


@command
def set_group_grants(ch, wid="", entry=None):
    """Package 79b: the group was edited in the player's catalog ("add a maneuver to the group"): what the node brings,
    its name and the word "style" are read again; grades, picks and prices stay."""
    n = mst.node(ch, wid)
    if n is None or not isinstance(entry, dict) or entry.get("id") != wid:
        _refuse(wid)
    try:
        new = _read_again(n, entry)
    except (TypeError, ValueError, KeyError, OverflowError) as e:
        raise CommandError("bad entry %s: %s" % (wid, e), "bad_entry", values=(wid,))
    return commit(replace(ch, weapons=tuple(new if e.weapon.name == wid else e for e in ch.weapons)),
                  "set_group_grants", "%s: what it brings" % wid, {"name": new.title or wid})


@command
def set_mastery_pick(ch, wid="", slot=0, bonus=""):
    """The bonus of one open slot (free: the grade was paid); "" clears it."""
    n = mst.node(ch, wid)
    if n is None:
        _refuse(wid)
    slot, bonus = _whole(slot), str(bonus or "")
    others = [p for p in n.picks if p.slot != slot]
    old = next((p for p in n.picks if p.slot == slot), None)
    if bonus:
        if slot not in mst.slots(wpn.MAX_LEVEL):
            raise CommandError("no bonus slot at level %d" % slot, "pick_no_slot", values=(slot,))
        used = old.used if old is not None and old.bonus == bonus else 0
        others.append(wpn.Pick(slot, bonus, used))
    elif old is None:
        raise CommandError("slot %d is empty" % slot, "pick_empty", values=(slot,))
    try:
        wpn.validate_picks(mst.level(ch, wid), mst.with_taken(ch, wid, others) if bonus else others)
    except wpn.PickError as e:
        raise CommandError(str(e), e.reason, values=e.values)
    new = _set_node(ch, replace(n, picks=tuple(sorted(others, key=lambda p: p.slot))))
    return commit(new, "set_mastery_pick", "%s slot %d: %s" % (wid, slot, bonus or "-"),
                  {"name": mst.stored_title(ch, wid), "bonus": bonus})


@command
def set_weapon_continues(ch, iid="", group=AUTO):
    """Package 85, 87B B-1.7: with which group / style the weapon is used (one trained by name continues it); "" =
    automatic. The attack record of the thing follows."""
    it = ch.item(iid)
    if group and group not in mst.groups(ch, it):
        raise CommandError("%s is not of that group" % it.name, "not_way", values=(it.name,))
    new = _chosen(ch, iid, group)
    record = rec.main_record(new, iid)
    if record is not None and not mst.is_named(record.group):
        way = mst.auto_way(new, new.item(iid))
        new = replace(new, attacks=tuple(replace(r, group=way) if r.rid == record.rid else r for r in new.attacks))
    return commit(new, "set_weapon_continues", "%s continues %s" % (iid, group or "automatic"), {"name": it.name})


def _chosen(ch, iid, group):
    return replace(ch, items=tuple(replace(x, continues=group) if x.iid == iid else x for x in ch.items))


def _plain_record(r, it):
    """A record that holds nothing but the way (all other fields are the defaults)."""
    grip = "two" if it.hands == rec.TWO_HANDED else "one"
    return r == AttackRecord(rid=r.rid, item=r.item, group=r.group, grip=grip)


def _fist_use(ch, it, way):
    """The way of the bare hand: kept in its record; "" = the best one."""
    if way and way not in mst.ways(ch, it):
        raise CommandError("%s cannot be used so" % it.name, "not_way", values=(it.name,))
    kept, group = [r for r in ch.attacks if r.item == it.iid], way or mst.UNARMED_NODE
    if kept:
        new = replace(ch, attacks=tuple(replace(r, group=group) if r.item == it.iid else r for r in ch.attacks))
    else:
        new = replace(ch, attacks=ch.attacks + (AttackRecord(rid=it.iid, item=it.iid, group=group),))
    return commit(new, "set_weapon_use", "%s used as %s" % (it.iid, way or "automatic"), {"name": it.name})


@command
def set_weapon_use(ch, iid="", way=AUTO):
    """way "" = automatic. Kept in the main attack record of the item (no new field of Item)."""
    it = ch.item(iid)
    if itm.unarmed(it):
        return _fist_use(ch, it, way)
    if not it.groups:
        raise CommandError("%s is not a weapon" % it.name, "not_weapon", values=(it.name,))
    if way and way not in mst.ways(ch, it):
        raise CommandError("%s cannot be used so" % it.name, "not_way", values=(it.name,))
    if way and not mst.is_named(way) or not way and mst.node(ch, mst.named_id(iid)) is None:
        ch = _chosen(ch, iid, way)     # package 87B: the use and "continues" are one choice
    record = rec.main_record(ch, iid)
    if record is None:
        if not way:
            return commit(ch, "set_weapon_use", "%s automatic" % iid, {"name": it.name})
        rid = "weapon:" + iid
        grip = "two" if it.hands == rec.TWO_HANDED else "one"
        new = replace(ch, attacks=ch.attacks + (AttackRecord(rid=rid, item=iid, group=way, grip=grip),))
    elif not way and _plain_record(record, it):
        new = replace(ch, attacks=tuple(r for r in ch.attacks if r.rid != record.rid))
    else:
        changed = replace(record, group=way or mst.auto_way(ch, it))
        new = replace(ch, attacks=tuple(changed if r.rid == record.rid else r for r in ch.attacks))
    return commit(new, "set_weapon_use", "%s used as %s" % (iid, way or "automatic"), {"name": it.name})
