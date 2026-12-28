"""What a weapon says about itself besides its card (package 87D), without Qt: the properties a level gave it, with their
source; the strength of a bow; is it loaded; and the bow that is made for a Str when it is bought."""
from wp.model import weapon_props as wpr

RATING, PER_STR = "str_rating", "price_per_str"


def _value(tr, key, v):
    if isinstance(v, bool):
        return tr("weapon.prop.%s.%s" % (key, "yes" if v else "no"))
    return tr("weapon.prop." + key, v=v)


def _line(tr, name, group, props):
    said = [_value(tr, k, v) for k, v in props.items() if k not in (wpr.IF_SHIELD, wpr.SAID, wpr.SAID_HIT, "damage_small")]
    said += [str(props[k]) for k in (wpr.SAID_HIT, wpr.SAID) if props.get(k)]
    if props.get(wpr.IF_SHIELD):
        said.append(tr("weapon.prop.if_shield"))
    return tr("weapon.prop.line", what=", ".join(said), name=name, group=group)


def lines(tr, ch, it):
    out = [_line(tr, *x) for x in wpr.shown(ch, it)]
    if it.weak_str:
        out.append(tr("weapon.weak_str"))
    if it.masterwork_crit:
        out.append(tr("weapon.masterwork_crit" if it.masterwork else "weapon.masterwork_crit_not", n=it.masterwork_crit))
    if it.parry_hardness:
        out.append(tr("weapon.parry_hardness", n=it.parry_hardness))
    if it.twf_trained:
        out.append(tr("weapon.twf_trained"))
    if it.str_rating is not None:
        out.append(tr("weapon.bow", n="%+d" % it.str_rating) + (tr("weapon.bow_lack") if wpr.bow_lack(ch, it) else ""))
    if wpr.empty(ch, it):
        out.append(tr("weapon.empty"))
    return out


def asks_strength(entry):
    """Is the bow made for a Str modifier chosen when it is taken?"""
    return bool(entry.get(PER_STR))


def prices(entry, unchecked=False):
    """(the price, what a point of Str adds) as they will be taken (package 94 C8): without the check of the shop too."""
    from wp.commands import catalog_take_cmds as ct
    both = entry.get("price_sp") or 0, entry[PER_STR]
    return tuple(ct.no_check(x) for x in both) if unchecked and entry.get("shop") else both


def with_strength(entry, n):
    """The entry of the bow for the Str modifier n: its price grows with every point."""
    n = max(0, int(n))
    return dict(entry, **{RATING: n, "price_sp": (entry.get("price_sp") or 0) + n * entry[PER_STR]})


def empty_things(ch, row):
    """The loaded-by-hand things of an attack row that are empty: (iid, ...)."""
    r = next((x for x in ch.attacks if x.rid == row["id"]), None)
    off = next((x.item for x in ch.attacks if r is not None and r.twf and x.rid == r.twf_off), None)
    return tuple(x.iid for x in ch.items if x.iid in (row["weapon"], off) and wpr.empty(ch, x))


def is_empty(ch, iid):
    return any(x.iid == iid and wpr.empty(ch, x) for x in ch.items)
