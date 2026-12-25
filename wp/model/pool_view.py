"""Resource pool values on read (RULES/resources.md "Resource pools"). Computed on read (D6).

max_of: the pool's max (a number, or a formula string evaluated on the current sheet, package 14 C).
current: the stored current as it is, never below 0; above the max it is shown as is (resources.md "Over max",
package 16 A6: no clamp).
Package 45: a COUNTER is a pool whose max is "" (echo points, wave / harvest charges ...): it has no max; its max
reads as its current (never over max, rests leave it as it is).
Package 68: ordered (the places), origin (the source of the hover), reminders.
"""

from wp.core import resource_types as rt
from wp.model import formulas as fx


def counter(pool):
    return isinstance(pool.max, str) and not pool.max.strip()


def max_of(ch, pool):
    """Pool max on read; a bad formula never raises here (it counts as 0, see formulas.safe_value)."""
    from wp.model import sheet_targets as stg
    if counter(pool):
        return current(ch, pool)
    return max(0, fx.safe_value(pool.max, ch) + stg.value(ch, stg.POOL_MAX + pool.pid))


def idle(ch, pool):
    """Package 87C: a counter of a combat (it has a number for the start of one) rests outside of a combat: shown grey."""
    return pool.combat_start != "" and not ch.in_combat


def current(ch, pool):
    return max(0, pool.current)


# ------------------------------------------------------------------ package 68: places, sources, actions
def ordered(ch, where=None):
    """The pools by their order inside a group (equal = as taken), of one place or all."""
    return tuple(sorted((p for p in ch.pools if where is None or p.where == where), key=lambda p: p.order))


def carrier_ref(pool):
    """(kind, carrier id, grant id) of a pool an item / a feat / a status brings, or None."""
    kind, _sep, rest = str(pool.source or "").partition(":")
    carrier, sep, grant = rest.partition(":")
    return (kind, carrier, grant) if sep and kind in CARRIERS else None


CARRIERS = {"item": ("items", "iid"), "feat": ("feats", "fid"), "status": ("statuses", "sid"),
            "group": ("weapons", "gid"),                     # package 79b: a weapon group / style
            "spell": ("spells", "spid")}                     # package 80: a spell with its own resource


def giver(ch, pool):
    """The ability that gives the pool (its feat record: a class / race ability or a feat with a grant), or None."""
    ref = carrier_ref(pool)
    if ref:
        return next((f for f in ch.feats if f.fid == ref[1]), None) if ref[0] == "feat" else None
    return next((f for f in ch.feats if "pools:" + pool.pid in f.brought), None)


def origin(ch, pool):
    """(name, record kind) of the record that gives the pool (the hover says where it is from); ("", "") = added by
    hand."""
    from wp.model import source_names as sn
    ref = carrier_ref(pool)
    if ref:
        return sn.record(ch, sn.GROUP + ":" + ref[1] if ref[0] == sn.GROUP else ref[1]) or ("", "")
    if not pool.source:
        return "", ""
    f = giver(ch, pool)
    if f is not None:
        return f.title or f.fid, sn.feat_kind(f)
    return sn.record(ch, pool.source.partition(":")[-1]) or ("", "")


def reminders(ch):
    """The reminder lines of the pools that ask for one: a place "reminder", or `remind` beside another place."""
    return tuple(("reminder.pool_count" if counter(p) else "reminder.pool",
                  (p.name, current(ch, p), max_of(ch, p)))
                 for p in ordered(ch) if p.remind or p.where == rt.REMINDER)
