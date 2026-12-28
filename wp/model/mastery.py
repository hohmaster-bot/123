"""Weapon mastery on the sheet (RULES/weapons.md "Ways of use", "Training any group"): the nodes of a character, the
ways a weapon can be used, the named weapon ("named:<iid>") and the free bonus slots. Qt-free, reads only.

A node = WeaponEntry. A way of a weapon = one of its groups, or its named node when that is on the sheet.
"""
from wp.core import weapons as wpn
from wp.model import group_sources as gs
from wp.model import items as itm
from wp.model.character import NAMED, WeaponEntry

BASIC_GROUP = "basic_simple"           # wp/catalog/weapons_catalog.py BASIC
UNARMED_NODE = "unarmed_combat"        # the branch of the fist (wp/catalog/weapons_catalog.py)


def named_id(iid):
    return NAMED + iid


def is_named(wid):
    return str(wid).startswith(NAMED)


def named_iid(wid):
    return str(wid)[len(NAMED):]


def node(ch, wid):
    return next((e for e in ch.weapons if e.weapon.name == wid), None)


def own_level(ch, wid):
    """The level a node has by itself (with the basics of its parents), 0 when it is not on the sheet."""
    if node(ch, wid) is None:
        return 0
    got = wpn.level(ch.weapon_catalog(), wid)
    return given(ch, wid, got) if is_named(wid) else got


def given(ch, wid, own=0):
    """Package 87A2: the level with what an ability gives with this very weapon (Feat.grants "weapon"); never paid, never
    stored."""
    from wp.model import grades                          # it reads the levels of the stances of the groups
    return grades.weapon_level(ch, named_iid(wid), own)


def level(ch, wid):
    """The effective level of a node. Package 85: a weapon trained by name has the larger of its own level and the level
    of the group it continues (the prices of training are counted on its own: wp/core/weapons.py)."""
    got = own_level(ch, wid)
    base = continued_of(ch, wid) if node(ch, wid) is not None else ""
    return max(got, own_level(ch, base)) if base else got


def groups(ch, it):
    """The groups a thing can be used with (package 87B B-1.7): the ones written at it, then every style of the sheet whose
    own list names its kind, whoever sold it."""
    own = tuple(it.groups)
    return own + tuple(e.gid for e in ch.weapons if e.gid not in own and e.arms and e.works_in(ch)
                       and arm_level(e, it) is not None)


def arm_level(e, it):
    """The level the list of the group says for this thing: its very entry of the catalog (package 93), else its kind; None = not there."""
    own = e.arm_level(it.source.removeprefix("catalog:")) if it.source else None
    return e.arm_level(it.wkind) if own is None else own


def _shipped_use(ch, gid):
    """A group that says how its thing is used (a throw) needs what its list says without standing on the sheet too (package 94 C4)."""
    from wp.model import weapon_props as wpr
    return wpr.uses()[gid] if wpr.can_use(ch, gid) else None


def needed(ch, gid, it):
    """The level this thing needs in this group (below it: -4): from the list of the style, else from the card; a basic group
    needs none, a named weapon what the group it continues needs."""
    if is_named(gid):
        got = groups(ch, it)
        if any(_basic(ch, g) for g in got):
            return 0
        gid = continued(ch, it)
    if _basic(ch, gid):
        return 0
    n = node(ch, gid) or _shipped_use(ch, gid)
    level = arm_level(n, it) if n is not None else None
    return it.required_level if level is None else level


def _basic(ch, gid):
    n = node(ch, gid)
    return gid == BASIC_GROUP or n is not None and n.weapon.basic


def unskilled(ch, gid, it):
    """Is the level below what the thing needs in this group (the -4)?"""
    return level(ch, gid) < needed(ch, gid, it)


def trained(ch, it):
    """The fitting groups the character has a level in: two or more = the player chooses with which one."""
    return tuple(g for g in groups(ch, it) if own_level(ch, g) > 0)


def continued(ch, it):
    """The group a weapon with its own name continues (RULES/weapons.md): the one chosen at the thing, else a style
    before a plain group, then the highest level; a tie = the first one. "" = none."""
    if it is None or not groups(ch, it):
        return ""
    if it.continues in groups(ch, it):
        return it.continues

    def rank(gid):
        n = node(ch, gid)
        return (n is not None and not n.weapon.basic, n is not None and n.style, own_level(ch, gid))
    return max(groups(ch, it), key=rank)


def continued_of(ch, wid):
    """continued() of a named node, "" for every other node and when the group is not on the sheet."""
    base = continued(ch, item_of(ch, wid)) if is_named(wid) else ""
    return base if base and node(ch, base) is not None else ""


def taken_picks(ch, wid, own=None):
    """The picks a named weapon takes from the group it continues: one per slot its own picks leave empty, up to its
    level, never one that breaks the rules of repeating beside them. own = the own picks to count beside."""
    base, n = continued_of(ch, wid), node(ch, wid)
    if not base or n is None:
        return ()
    have = list(n.picks if own is None else own)
    top, out = level(ch, wid), []
    for p in sorted(node(ch, base).picks, key=lambda q: q.slot):
        used = {q.slot for q in have}
        if p.slot in used or p.slot > top or not wpn.repeats_ok(have + [p]):
            continue
        if wpn.slot_tier(p.slot) != wpn.SPEC and not all(s in used for s in wpn.SPEC_SLOTS):
            continue
        have.append(p)
        out.append(p)
    return tuple(out)


def picks_of(ch, wid):
    """THE picks of a node as they count now: ((pick, from), ...); from = "" its own, else the group it came from."""
    n = node(ch, wid)
    if n is None:
        return ()
    if not is_named(wid):
        return tuple((p, "") for p in n.picks)
    base, top = continued_of(ch, wid), level(ch, wid)
    out = [(p, "") for p in n.picks if p.slot <= top]     # a slot the level lost (the style taken off) does not count
    out += [(p, base) for p in taken_picks(ch, wid)]
    return tuple(sorted(out, key=lambda x: x[0].slot))


def level_with(ch, it, gid):
    """THE LEVEL of a group / style with the weapon it (package 84, RULES/combat.md "Techniques of a group"): the best of
    the group itself, a variety inside it that the weapon is of, the weapon trained by its own name. Never another group
    of the thing. it = None: the bare hand."""
    wids, catalog = [gid], ch.weapon_catalog()
    if it is None or itm.unarmed(it):
        wids.append(UNARMED_NODE)
    if it is not None:
        wids += [g for g in groups(ch, it) if g != gid and g in catalog and gid in wpn.ancestors(catalog, g)]
        wids.append(named_id(it.iid))
    return max(own_level(ch, w) for w in wids)           # own: a named weapon lends no level to another group


def level_in_use(ch, gid, kinds=()):
    """THE LEVEL with the weapons of the group (of one of the kinds) in the hands now; none = the level of the group."""
    from wp.model import records as rec                  # it imports this module
    held = [it for it in ch.items if itm.in_hand(it) and gid in rec.attack_groups(it, ch) and (not kinds or it.wkind in kinds)]
    if held:
        return max(level_with(ch, it, gid) for it in held)
    if any(it.groups or it.kind == "weapon" for it in ch.items if itm.in_hand(it)):
        return level(ch, gid)
    return level_with(ch, next((it for it in ch.items if itm.unarmed(it)), None), gid)


def item_of(ch, wid):
    """The item of a named node, or None (the node stays when the item goes)."""
    if not is_named(wid):
        return None
    return next((it for it in ch.items if it.iid == named_iid(wid)), None)


def can_be_named(it):
    """Every weapon with groups may be trained as a named weapon; unarmed combat has its own node."""
    return bool(it.groups) and not itm.unarmed(it)


def ways(ch, it):
    out = groups(ch, it)
    if can_be_named(it) and node(ch, named_id(it.iid)) is not None:
        out += (named_id(it.iid),)
    return out


def auto_way(ch, it):
    """The way chosen at the thing (package 87B), else one without the -4 with the highest level, a tie = the first one
    (combat.md). Package 85: the weapon by its name wins over the group it continues (it has everything that group has, and
    its own)."""
    out = ways(ch, it)
    if not out:
        return ""
    best = it.continues if it.continues in out else max(out, key=lambda w: (not unskilled(ch, w, it), level(ch, w)))
    named = named_id(it.iid)
    if named in out and best == continued(ch, it) and level(ch, named) >= level(ch, best):
        return named
    return best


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
                       stance_only=bool(entry.get("stance_only", False)),
                       module=str(entry.get("module", "")), unarmed=bool(entry.get("unarmed", False)), arms=gs.arms_from(entry))


def slots(weapon_level):
    """The bonus slots a level opens (5..12)."""
    every = tuple(wpn.SPEC_SLOTS) + tuple(wpn.EXPERT_SLOTS) + (wpn.MASTER_SLOT,)
    return tuple(s for s in every if s <= weapon_level)


def free_slots(ch, wid):
    n = node(ch, wid)
    if n is None:
        return ()
    used = {p.slot for p, _from in picks_of(ch, wid)}
    return tuple(s for s in slots(level(ch, wid)) if s not in used)


def with_taken(ch, wid, own):
    """The own picks together with what would be taken beside them (what validate_picks looks at)."""
    return list(own) + list(taken_picks(ch, wid, own))


def allowed_bonuses(ch, wid, slot):
    """The bonus ids that may stand in the slot beside the other picks."""
    n, top = node(ch, wid), level(ch, wid)
    others = [p for p in n.picks if p.slot != slot and (not is_named(wid) or p.slot <= top)]
    out = []
    for bonus in wpn.BONUS_TIER:
        try:
            wpn.validate_picks(top, with_taken(ch, wid, others + [wpn.Pick(slot, bonus)]))
        except wpn.PickError:
            continue
        out.append(bonus)
    return tuple(out)
