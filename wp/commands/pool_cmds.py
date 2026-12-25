"""Resource pools (RULES/resources.md "Resource pools", package 13 C): Ki-like counters at character
level. add_pool / edit_pool / remove_pool / spend_pool / restore_pool. Rests and start_combat restore
pools by their rule (restore_by); a status may pay its per-round cost from a pool (buffs.md).
"""
import dataclasses
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core import formula as fm
from wp.core import resource_types as rt
from wp.model import formulas as fx
from wp.model import blocks as blk
from wp.model import ids
from wp.model import mastery as mst
from wp.model import pool_view as pv
from wp.model.character import ResourcePool

SHORT_REST = "short_rest"
LONG_REST = "long_rest"
COMBAT_START = "combat_start"
MANUAL = "manual"
LONG_REST_DOWN = "long_rest_down"      # package 89B: a long rest takes one off ("gone for two long rests")
RESTORES = (SHORT_REST, LONG_REST, COMBAT_START, MANUAL, LONG_REST_DOWN)
_FIELDS = tuple(f.name for f in dataclasses.fields(ResourcePool) if f.name != "pid")


def _check(p):
    if not p.name:
        raise CommandError("a pool needs a name", "pool_needs_name")
    if p.restore not in RESTORES:
        raise CommandError("restore must be one of %s" % ", ".join(RESTORES), "restore_must_one", values=", ".join(RESTORES))
    try:
        if not pv.counter(p):          # package 45: "" = a counter without a max
            fx.validate(p.max)         # a number or a formula (package 14 C)
    except fm.FormulaError as e:
        raise CommandError("bad pool max formula %r: %s" % (p.max, e), "bad_pool_max_formula", values=(p.max, e))
    if p.where not in rt.WHERE:        # package 68
        raise CommandError("where must be one of %s" % ", ".join(rt.WHERE), "not_allowed", values=(p.where,), allowed=rt.WHERE)
    if (not isinstance(p.max, str) and p.max < 0) or p.current < 0:
        raise CommandError("pool values cannot be negative", "pool_values_cannot_negative")
    return p


def _find(ch, pid):
    p = next((x for x in ch.pools if x.pid == pid), None)
    if p is None:
        raise CommandError("no pool %r" % (pid,), "no_pool", values=(pid,))
    return p


def _put(ch, p):
    return replace(ch, pools=tuple(p if x.pid == p.pid else x for x in ch.pools))


def restore_by(ch, rule):
    """Pools with this restore rule go back to max (called by short_rest, long_rest, start_combat); a counter of long rests
    loses one instead."""
    if rule == LONG_REST_DOWN:
        return replace(ch, pools=tuple(replace(p, current=max(0, p.current - 1)) if p.restore == rule else p for p in ch.pools))
    return replace(ch, pools=tuple(replace(p, current=max(p.current, pv.max_of(ch, p))) if p.restore == rule else p
                                   for p in ch.pools))   # an over-max value is not lowered ("Over max")


def start_numbers(ch):
    """Package 85: a resource with a number for the start of a combat ("combat_start") is set to it; "style" in the
    formula = the level of the group that brings it."""
    return replace(ch, pools=tuple(p if p.combat_start == "" else replace(p, current=max(0, _start_of(ch, p)))
                                   for p in ch.pools))


def _start_of(ch, p):
    ref = pv.carrier_ref(p)
    level = mst.level_in_use(ch, ref[1]) if ref and ref[0] == "group" else 0
    try:
        return fm.evaluate(str(p.combat_start), dict(fx.variables(ch), style=level))
    except (fm.FormulaError, TypeError, ValueError):
        return 0


@command
def add_pool(ch, name="", max=0, current=None, restore=MANUAL, where=rt.RESOURCES):
    """max: a number or a formula (buffs.md "Formulas"); current defaults to the max on the current sheet."""
    m = max if isinstance(max, str) else int(max)
    p = _check(ResourcePool(pid=ids.make_id(name or "pool", (x.pid for x in ch.pools)), name=name, max=m,
                            current=0 if current is None else int(current), restore=restore, where=where, actions=()))
    if current is None:
        p = replace(p, current=pv.max_of(ch, p))
    return commit(replace(ch, pools=ch.pools + (p,)), "add_pool", "pool %s %d/%d" % (p.name, p.current, pv.max_of(ch, p)),
                  {"pid": p.pid})


@command
def edit_pool(ch, pid="", **fields):
    unknown = set(fields) - set(_FIELDS)
    if unknown:
        raise CommandError("unknown pool fields: %s" % ", ".join(sorted(unknown)), "unknown_pool_fields", values=", ".join(sorted(unknown)))
    p = _check(replace(_find(ch, pid), **fields))
    return commit(_put(ch, p), "edit_pool", "pool %s: %s" % (p.name, ", ".join(sorted(fields)) or "no change"))


@command
def remove_pool(ch, pid=""):
    p = _find(ch, pid)
    if pv.carrier_ref(p):              # package 68: it would come back at once: it lives in its source (D-SRC)
        raise CommandError("%s comes from its source" % p.name, "pool_from_source", values=(p.name, pv.origin(ch, p)[0]))
    return commit(replace(ch, pools=tuple(x for x in ch.pools if x.pid != pid)), "remove_pool", "pool %s removed" % p.name)


@command
def spend_pool(ch, pid="", n=1):
    p = _find(ch, pid)
    n = int(n)
    if n < 0:
        raise CommandError("cannot spend a negative amount", "cannot_spend_negative_amount")
    have = pv.current(ch, p)               # as stored (over max kept, package 16 A6)
    if have - n < 0:
        raise CommandError("not enough %s: need %d, have %d" % (p.name, n, have), "not_enough_need_have", values=(p.name, n, have))
    return commit(_put(ch, replace(p, current=have - n)), "spend_pool", "%s -%d" % (p.name, n))


@command
def restore_pool(ch, pid=""):
    p = _find(ch, pid)
    if blk.restore_blocked(ch, "pool:" + pid):
        raise CommandError("restoring %s is blocked by %s" % (p.name, ", ".join(blk.restore_block_reasons(ch, "pool:" + pid))), "restoring_blocked", values=(p.name, ", ".join(blk.restore_block_reasons(ch, "pool:" + pid))))
    m = max(p.current, pv.max_of(ch, p))   # an over-max value is not lowered
    return commit(_put(ch, replace(p, current=m)), "restore_pool", "%s restored to %d" % (p.name, m))


@command
def gain_pool(ch, pid="", amount="1"):
    """Package 45 (Otstupnik "once a day restore Int mod"): add an amount (a number or a formula over the sheet, e.g.
    "int_mod"; read now) to the current of a pool, up to its max (an over-max value is not lowered); refused while a
    block_restore covers the pool; a negative amount counts 0; a counter (max "") just grows."""
    p = _find(ch, pid)
    if blk.restore_blocked(ch, "pool:" + pid):
        raise CommandError("restoring %s is blocked by %s" % (p.name, ", ".join(blk.restore_block_reasons(ch, "pool:" + pid))), "restoring_blocked", values=(p.name, ", ".join(blk.restore_block_reasons(ch, "pool:" + pid))))
    try:
        fx.validate(amount)
    except fm.FormulaError as e:
        raise CommandError("bad amount %r: %s" % (amount, e), "bad_pool_max_formula", values=(amount, e))
    n = max(0, fx.safe_value(amount, ch))
    have, top = pv.current(ch, p), pv.max_of(ch, p)
    new = have + n if pv.counter(p) else max(have, min(top, have + n))      # a counter has no max
    return commit(_put(ch, replace(p, current=new)), "gain_pool", "%s +%d -> %d" % (p.name, new - have, new),
                  {"gained": new - have})


@command
def transfer_pool_mana(ch, pid="", amount=0):
    """Package 45 (Otstupnik, owner text: an action moves any amount of free mana into the unstable energy and back):
    amount > 0 moves mana into the pool, amount < 0 moves the pool back into mana. Refused when the source has less,
    or the target would go above its max (assumption Q335)."""
    from wp.model import derived_view as dv
    p = _find(ch, pid)
    n = int(amount)
    mana = dv.mana_pool(ch)
    have, top = pv.current(ch, p), pv.max_of(ch, p)
    if n == 0:
        raise CommandError("nothing to move", "out_of_range", values=(n, None, None))
    src_have, dst_have, dst_max = (mana.current, have, top) if n > 0 else (have, mana.current, mana.max)
    if src_have < abs(n):
        raise CommandError("not enough: need %d, have %d" % (abs(n), src_have), "not_enough_need_have",
                           values=("mana" if n > 0 else p.name, abs(n), src_have))
    if dst_have + abs(n) > dst_max:
        raise CommandError("above the max: %d + %d > %d" % (dst_have, abs(n), dst_max), "transfer_over_max",
                           values=(dst_have, abs(n), dst_max))
    new = replace(_put(ch, replace(p, current=have + n)), mana=replace(ch.mana, current=ch.mana.current - n))
    return commit(new, "transfer_pool_mana", "mana %+d, %s %+d" % (-n, p.name, n), {"moved": n})
