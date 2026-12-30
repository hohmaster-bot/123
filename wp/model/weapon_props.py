"""What a weapon becomes by the lines of a weapon group (package 87D N8; RULES/weapons.md "A weapon that changes with the
level"): StyleLine.props, read here and nowhere else.

props = fields of the weapon card with their new value (finesse, double, damage_small, damage_medium, durability,
damage_mult, range_ft, hands) and four words of its own: if_shield (only with a shield in the hands), reload (the actions of
loading), reload_both (all of the kind are loaded by one press). Package 93: range_least (the range is at least so much), unskilled
(the penalty of who is below the level the thing needs), said / said_hit (the words that stand beside the
throw of the damage / of the attack).
card(ch, item, gid) = the card as an attack with the group gid sees it; held(ch, item) = as the thing itself is seen now (by
the group it is used with). A line works from its level, under its rule set, for its kinds of weapon."""
import functools
import io
import json
import os
from dataclasses import fields, replace

from wp.core import bonuses as bo
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import items as itm
from wp.model import mastery as mst
from wp.model.character import SHIELD, Item
from wp.model.maneuver_records import of_rules

NAMES = frozenset(f.name for f in fields(Item))
IF_SHIELD, RELOAD, RELOAD_BOTH = "if_shield", "reload", "reload_both"
KIND = "attack_kind"                   # the field of a card: melee / ranged / thrown
RANGE_LEAST, UNSKILLED, SAID, SAID_HIT = "range_least", "unskilled", "said", "said_hit"           # package 93
OWN = (IF_SHIELD, RELOAD, RELOAD_BOTH, RANGE_LEAST, UNSKILLED, SAID, SAID_HIT)
PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules_data", "loading.json")
with io.open(PATH, encoding="utf-8") as _f:
    LOADING = dict(json.load(_f)["kinds"])             # {kind of weapon: {rule set or "": actions}}


def _shield(ch):
    return any(itm.in_hand(x) and (x.kind == SHIELD or x.shield_type) for x in ch.items)


@functools.lru_cache(maxsize=None)
def uses():
    """{group: the shipped group} with only the lines that say HOW its thing is used (a throw): they need no group on the sheet, who
    has not learned it pays the usual penalty (package 94 C4)."""
    from wp.catalog import store
    out = {}
    for e in store.load_shipped("weapon_groups").entries:
        if any(KIND in (x.get("props") or {}) for x in e.get("lines", ())):
            n = mst.node_from_entry(e)
            out[e["id"]] = replace(n, lines=tuple(x for x in n.lines if KIND in (x.props or {})))
    return out


def can_use(ch, gid):
    """Does the group say how its thing is used (a throw) under the rule set of this hero?"""
    n = uses().get(gid)
    return n is not None and n.works_in(ch)


def _any(ch, item):
    return any(g in uses() for g in item.groups) or any(line.props for e in ch.weapons for line in e.lines)


def lines(ch, item, gid):
    """The lines with properties that work for this thing used with the group gid (a weapon by its name: the group it
    continues)."""
    if item is None or not _any(ch, item):
        return ()
    if mst.is_named(gid):
        gid = mst.way_group(gid) or mst.continued(ch, item)
    e = mst.node(ch, gid) or uses().get(gid)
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
    got = lines(ch, item, gid)
    more = _changes(got)
    far = max([int(line.props[RANGE_LEAST]) for _e, line in got if RANGE_LEAST in line.props] or [0])
    if far > more.get("range_ft", item.range_ft if item is not None else 0):
        more["range_ft"] = far
    return replace(item, **more) if more else item


def unskilled(ch, item, gid):
    """[the smaller penalty, ...] a line of the group gives who is below the needed level (package 93: the short bow of a novice)."""
    return [int(line.props[UNSKILLED]) for _e, line in lines(ch, item, gid) if UNSKILLED in line.props]


def said(ch, item, gid, key=SAID):
    """The words the lines of the group put beside the throw of this thing."""
    return tuple(str(line.props[key]) for _e, line in lines(ch, item, gid) if line.props.get(key))


def way(ch, item):
    """The group a thing is used with now: the one of its attack, else the automatic one."""
    from wp.model import records as rec
    r = rec.main_record(ch, item.iid)
    return r.group if r is not None else mst.auto_way(ch, item)


def held(ch, item):
    return card(ch, item, way(ch, item)) if item is not None and item.groups and _any(ch, item) else item


def shown(ch, item):
    """((the name of the line, its group, {field: value}), ...) that change this thing now: said at the thing."""
    if item is None or not item.groups or not _any(ch, item):
        return ()
    return tuple((line.name, e.title or e.gid, dict(line.props)) for e, line in lines(ch, item, way(ch, item)))


def hands(ch, item):
    return held(ch, item).hands


# ------------------------------------------------------------------ loading (package 87D N5)
def _reload_base(ch, item):
    """The number of the thing itself, else the shortest one the techniques of its groups give, else the one of its kind in this
    rule set."""
    if item.reload is not None:
        return int(item.reload)
    got = [int(line.props[RELOAD]) for gid in mst.groups(ch, item) for _e, line in lines(ch, item, gid) if RELOAD in line.props]
    kind = LOADING.get(item.wkind) or {}
    return min(got) if got else int(kind.get(ch.mechanics.mid, kind.get("", 0)))


def _reload_effects(ch, item):
    """Package 93: the effects on "reload" (Rapid Reload: -1); one with a weapon counts for that thing, kind or group, one that
    lies on a weapon for that weapon."""
    ids, ctx, out = {None, "", item.iid, item.wkind} | set(item.groups), None, []
    weapons = {x.iid for x in ch.items if x.kind == "weapon" and x.iid != item.iid}
    for src, e in blk.active_effects(ch):
        if e.target == RELOAD and e.weapon in ids and not (e.weapon in (None, "") and src in weapons):
            ctx = dv.context(ch) if ctx is None else ctx
            if e.applies(ctx):
                out.append(e.as_bonus(src, ctx))
    return bo.stack(out)


def reload_cost(ch, item):
    """The actions of loading; 0 = it is never empty and nobody asks."""
    if item is None or item.kind != "weapon":
        return 0
    base = _reload_base(ch, item)
    return max(0, base + _reload_effects(ch, item)) if base > 0 else 0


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
