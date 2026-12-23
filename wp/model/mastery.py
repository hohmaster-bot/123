"""Weapon mastery on the sheet (RULES/weapons.md "Ways of use", "Training any group"): the nodes of a character, the
ways a weapon can be used, the named weapon ("named:<iid>") and the free bonus slots. Qt-free, reads only.

A node = WeaponEntry. A way of a weapon = one of its groups, or its named node when that is on the sheet.
"""
from wp.core import weapons as wpn
from wp.model import group_sources as gs
from wp.model import items as itm
from wp.model.character import WeaponEntry

NAMED = "named:"


def named_id(iid):
    return NAMED + iid


def is_named(wid):
    return str(wid).startswith(NAMED)


def named_iid(wid):
    return str(wid)[len(NAMED):]


def node(ch, wid):
    return next((e for e in ch.weapons if e.weapon.name == wid), None)


def level(ch, wid):
    """The effective level of a node, 0 when it is not on the sheet."""
    return wpn.level(ch.weapon_catalog(), wid) if node(ch, wid) is not None else 0


def item_of(ch, wid):
    """The item of a named node, or None (the node stays when the item goes)."""
    if not is_named(wid):
        return None
    return next((it for it in ch.items if it.iid == named_iid(wid)), None)


def can_be_named(it):
    """Every weapon with groups may be trained as a named weapon; unarmed combat has its own node."""
    return bool(it.groups) and not itm.unarmed(it)


def ways(ch, it):
    out = tuple(it.groups)
    if can_be_named(it) and node(ch, named_id(it.iid)) is not None:
        out += (named_id(it.iid),)
    return out


def auto_way(ch, it):
    """The way with the highest level, a tie = the first one (assumption of the architect, combat.md)."""
    out = ways(ch, it)
    return max(out, key=lambda w: level(ch, w)) if out else ""


def stored_title(ch, wid):
    """The name the sheet keeps: of a named weapon the item name while the item is there."""
    it = item_of(ch, wid)
    if it is not None:
        return it.name
    n = node(ch, wid)
    return n.title if n is not None else ""


def node_from_entry(entry):
    """A level 0 node from a catalog entry of a weapon group, with what it brings (package 79b)."""
    maneuvers, stances, pools = gs.from_entry(entry)
    return WeaponEntry(wpn.Weapon(name=str(entry["id"]), scale=int(entry.get("scale", 1)),
                                  difficulty=int(entry.get("difficulty", 1)),
                                  parents=tuple(str(p) for p in entry.get("parents", ()) or ()),
                                  basic=bool(entry.get("basic", False))),
                       title=str(entry.get("name", "")), style=bool(entry.get("style", False)),
                       maneuvers=maneuvers, stances=stances, pools=pools, lines=gs.lines_from(entry),
                       stance_only=bool(entry.get("stance_only", False)))


def slots(weapon_level):
    """The bonus slots a level opens (5..12)."""
    every = tuple(wpn.SPEC_SLOTS) + tuple(wpn.EXPERT_SLOTS) + (wpn.MASTER_SLOT,)
    return tuple(s for s in every if s <= weapon_level)


def free_slots(ch, wid):
    n = node(ch, wid)
    if n is None:
        return ()
    used = {p.slot for p in n.picks}
    return tuple(s for s in slots(level(ch, wid)) if s not in used)


def allowed_bonuses(weapon_level, picks, slot):
    """The bonus ids that may stand in the slot beside the other picks."""
    others = [p for p in picks if p.slot != slot]
    out = []
    for bonus in wpn.BONUS_TIER:
        try:
            wpn.validate_picks(weapon_level, others + [wpn.Pick(slot, bonus)])
        except wpn.PickError:
            continue
        out.append(bonus)
    return tuple(out)
