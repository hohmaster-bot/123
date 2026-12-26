"""The resources brought by items, feats and statuses (package 68; RULES/resources.md "Resources from sources").

A carrier lists what it brings (Item.pools / Feat.pools / Status.pools: PoolGrant). sync(before, after) runs after
every command (commands/base.dispatch) and keeps Character.pools equal to that list:
- a new grant (the item taken, the status switched on) -> a pool with its start value (no start = full);
- the carrier gone or the status off -> its pool is gone too;
- the grant edited -> the pool takes the new texts and numbers and keeps its current value;
- a pool removed while its carrier still brings it comes back as it was (it is removed at its source).
A class or race ability brings its pools by itself (model/races.take_ability): not here.
"""
from dataclasses import replace

from wp.core.effects import is_effective
from wp.core.resource_types import ResourcePool
from wp.model import formulas as fx
from wp.model import ids
from wp.model import pool_view as pv
from wp.model import stance_view as stv

SHARED = ("name", "max", "restore", "where", "order", "icon", "remind", "actions", "combat_start", "auto")


def grants(ch):
    """{source ref: PoolGrant} of every carrier that acts (an active status; an item wherever it is, like its
    rerolls)."""
    out = {}
    for kind, (coll, key) in pv.CARRIERS.items():
        for x in getattr(ch, coll):
            if x.pools and (kind != "status" or is_effective(x)) and (kind != "feat" or stv.reached(ch, x)) \
                    and (kind != "group" or x.works_in(ch)):
                for g in x.pools:
                    out["%s:%s:%s" % (kind, getattr(x, key), g.pid)] = g
    return out


def _shared(ref, g):
    return dict({f: getattr(g, f) for f in SHARED}, name=g.name or g.pid, source=ref)


def _new(ch, ref, g):
    pool = ResourcePool(ids.unique(g.pid, {p.pid for p in ch.pools}), current=0, auto_off=g.auto_off, **_shared(ref, g))
    start = pv.max_of(ch, pool) if g.start == "" and not pv.counter(pool) else fx.safe_value(g.start or 0, ch)
    return replace(pool, current=max(0, start))


def anew(ch, kind, oid):
    """Package 88: the resources a carrier brings start again (the same mode chosen once more)."""
    want = {ref: g for ref, g in grants(ch).items() if ref.startswith("%s:%s:" % (kind, oid))}
    return replace(ch, pools=tuple(replace(p, current=_new(ch, p.source, want[p.source]).current) if p.source in want else p for p in ch.pools))


def sync(before, after):
    want, had = grants(after), grants(before)
    live = {p.source: p for p in after.pools if pv.carrier_ref(p)}
    if not want and not live:
        return after
    pools = []
    for p in after.pools:
        if p.source not in live:
            pools.append(p)
        elif p.source in want:
            g, old = want[p.source], had.get(p.source)
            pools.append(p if old is None or g == old else replace(p, **_shared(p.source, g)))
    missing = [ref for ref in want if ref not in live]
    if tuple(pools) != after.pools:
        after = replace(after, pools=tuple(pools))
    gone = {p.source: p for p in before.pools if p.source in missing and p.source in had}
    for ref in missing:
        after = replace(after, pools=after.pools + (gone.get(ref) or _new(after, ref, want[ref]),))
    return after
