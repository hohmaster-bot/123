"""What a weapon becomes by the lines of a weapon group (package 87D N8; RULES/weapons.md "A weapon that changes with the
level"): StyleLine.props, read here and nowhere else.

props = fields of the weapon card with their new value (finesse, double, damage_small, damage_medium, durability,
damage_mult, range_ft, hands) and four words of its own: if_shield (only with a shield in the hands), reload (the actions of
loading), reload_both (all of the kind are loaded by one press).
card(ch, item, gid) = the card as an attack with the group gid sees it; held(ch, item) = as the thing itself is seen now (by
the group it is used with). A line works from its level, under its rule set, for its kinds of weapon."""
from dataclasses import fields, replace

from wp.model import items as itm
from wp.model import mastery as mst
from wp.model.character import SHIELD, Item
from wp.model.maneuver_records import of_rules

NAMES = frozenset(f.name for f in fields(Item))
IF_SHIELD, RELOAD, RELOAD_BOTH = "if_shield", "reload", "reload_both"
OWN = (IF_SHIELD, RELOAD, RELOAD_BOTH)


def _shield(ch):
    return any(itm.in_hand(x) and (x.kind == SHIELD or x.shield_type) for x in ch.items)


def _any(ch):
    return any(line.props for e in ch.weapons for line in e.lines)


def lines(ch, item, gid):
    """The lines with properties that work for this thing used with the group gid (a weapon by its name: the group it
    continues)."""
    if item is None or not _any(ch):
        return ()
    if mst.is_named(gid):
        gid = mst.continued(ch, item)
    e = mst.node(ch, gid)
    if e is None or not e.works_in(ch):
        return ()
    out = []
    for line in e.lines:
        if not line.props or line.kinds and item.wkind not in line.kinds or not of_rules(ch, line.module):
            continue
        have = mst.level_with(ch, item, gid)
        if have < line.level or line.until_level and have >= line.until_level:
            continue
        if line.props.get(IF_SHIELD) and not _shield(ch):
            continue
        out.append((e, line))
    return tuple(out)


def _changes(got):
    out = {}
    for _e, line in got:
        out.update({k: v for k, v in line.props.items() if k in NAMES and k not in OWN})
    return out


def card(ch, item, gid):
    more = _changes(lines(ch, item, gid))
    return replace(item, **more) if more else item


def way(ch, item):
    """The group a thing is used with now: the one of its attack, else the automatic one."""
    from wp.model import records as rec
    r = rec.main_record(ch, item.iid)
    return r.group if r is not None else mst.auto_way(ch, item)


def held(ch, item):
    return card(ch, item, way(ch, item)) if item is not None and item.groups and _any(ch) else item


def shown(ch, item):
    """((the name of the line, its group, {field: value}), ...) that change this thing now: said at the thing."""
    if item is None or not item.groups or not _any(ch):
        return ()
    return tuple((line.name, e.title or e.gid, dict(line.props)) for e, line in lines(ch, item, way(ch, item)))


def hands(ch, item):
    return held(ch, item).hands


# ------------------------------------------------------------------ loading (package 87D N5)
def reload_cost(ch, item):
    """The actions of loading; 0 = it is never empty. The number of the thing itself wins (0 = switched off at the thing), else
    the line of a group it is used with."""
    if item is None or not item.groups:
        return 0
    if item.reload is not None:
        return max(0, int(item.reload))
    if not _any(ch):
        return 0
    return max([int(line.props[RELOAD]) for gid in mst.groups(ch, item) for _e, line in lines(ch, item, gid)
                if RELOAD in line.props] or [0])


def empty(ch, item):
    return bool(item is not None and item.unloaded and reload_cost(ch, item))


def loaded_with(ch, item):
    """The things one press loads: this one, and with the line for it every empty one of the kind in the hands."""
    both = any(line.props.get(RELOAD_BOTH) for gid in mst.groups(ch, item) for _e, line in lines(ch, item, gid))
    return tuple(x for x in ch.items if x.iid == item.iid or both and itm.in_hand(x) and x.wkind == item.wkind and empty(ch, x))


def shot(ch, iids):
    """ch after an attack with these things: the ones that are loaded by hand are empty."""
    gone = {it.iid for it in ch.items if it.iid in iids and reload_cost(ch, it)}
    return replace(ch, items=tuple(replace(it, unloaded=True) if it.iid in gone else it for it in ch.items)) if gone else ch


def all_loaded(ch):
    """Outside of a combat there is time enough."""
    return replace(ch, items=tuple(replace(it, unloaded=False) if it.unloaded else it for it in ch.items)) if any(
        it.unloaded for it in ch.items) else ch


# ------------------------------------------------------------------ the strength of a bow
def bow_lack(ch, item):
    """Is the character too weak for the bow (Item.str_rating)?"""
    from wp.model import derived_view as dv
    return item is not None and item.str_rating is not None and dv.ability_mod(ch, "str") < item.str_rating
