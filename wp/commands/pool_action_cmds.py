"""The actions of a resource (package 68; data: PoolAction, wp/model/pool_actions.py).

pool_action(pid, action, n, back): runs one action of the pool as ONE step (journal, undo): spend / restore change the
pool by the amount of the data; a transfer moves n units (0 = the amount of the data), back = the other way of a
both-ways transfer. Refused like the commands it stands for: the giving side has less (not_enough_need_have), the
getting side would go above its maximum (transfer_over_max, Q335), a blocked restore. In combat the press spends its
actions like every other press (package 83 B, repaired in package 90; RULES/combat.md "Actions").
"""
from dataclasses import replace

from wp.commands import pool_cmds as pc
from wp.commands import resource_cmds as rc
from wp.commands.action_cmds import pay_press
from wp.commands.base import CommandError, command, commit
from wp.core import damage as dm
from wp.core import resource_types as rt
from wp.model import blocks as blk
from wp.model import pool_actions as pa
from wp.model import pool_view as pv


def _change(ch, rid, value):
    if rid in pa.SHEET:
        return rc._put(ch, rid, dm.set_value(rc._get(ch, rid), value))
    return pc._put(ch, replace(pc._find(ch, rid[len(pa.POOL):]), current=value))


def _side(ch, pool, rid):
    got = pa.read(ch, pool, rid)
    if got is None:
        raise CommandError("no resource %r" % (rid,), "unknown_resource", values=(rid,))
    return got


def transfer(ch, pool, act, n, back=False):
    """(new character, info) of n units moved."""
    gives, gets, per, plus = pa.sides(act, back, ch)
    have, _top, gives_name = _side(ch, pool, gives)
    old, top, gets_name = _side(ch, pool, gets)
    need, more = n * per, n * plus
    if have < need:
        raise CommandError("not enough: need %d, have %d" % (need, have), "not_enough_need_have",
                           values=(gives_name, need, have))
    if top is not None and not back and str(act.gives).strip() and old < top:
        more = min(more, top - old)            # package 89B: the last point gives what fits
    if top is not None and old + more > top:
        raise CommandError("above the max: %d + %d > %d" % (old, more, top), "transfer_over_max",
                           values=(old, more, top))
    ch = _change(ch, pa.resource_id(pool, gives), have - need)
    ch = _change(ch, pa.resource_id(pool, gets), old + more)
    return ch, {"gives": gives_name, "given": need, "gets": gets_name, "gained": more}


@command
def pool_action(ch, pid="", action="", n=0, back=False):
    pool = pc._find(ch, pid)
    act = pa.find(pool, action)
    if act is None:
        raise CommandError("no action %r of %s" % (action, pool.name), "no_pool_action", values=(pool.name, action))
    if act.rest and ch.in_combat:
        raise CommandError("%s is for a rest" % (act.name or pool.name), "only_out_of_combat", values=(act.name or pool.name,))
    n = int(n) or pa.amount(ch, act)
    if n < 1:
        raise CommandError("nothing to move", "out_of_range", values=(n, 1, None), min=1, max=None, parameter="n")
    info = {"label": (act.back_name if back else act.name)}
    if act.kind == rt.TRANSFER:
        if back and not act.both_ways:
            raise CommandError("%s goes one way" % action, "pool_action_one_way", values=(act.name or pool.name,))
        new, moved = transfer(ch, pool, act, n, back)
        info.update(moved)
    else:
        have, top = pv.current(ch, pool), pv.max_of(ch, pool)
        if act.kind == rt.SPEND:
            if have < n:
                raise CommandError("not enough %s: need %d, have %d" % (pool.name, n, have), "not_enough_need_have",
                                   values=(pool.name, n, have))
            value = have - n
            info.update(gives=pool.name, given=n)
        else:
            if blk.restore_blocked(ch, pa.POOL + pid):
                why = ", ".join(blk.restore_block_reasons(ch, pa.POOL + pid))
                raise CommandError("restoring %s is blocked by %s" % (pool.name, why), "restoring_blocked",
                                   values=(pool.name, why))
            value = have + n if pv.counter(pool) else max(have, min(top, have + n))
            info.update(gets=pool.name, gained=value - have)
        new = _change(ch, pa.POOL + pid, value)
        if act.empties and any(p.pid == act.empties for p in new.pools):
            new = _change(new, pa.POOL + act.empties, 0)
    info["cost_actions"] = act.cost_actions
    new, info = pay_press(new, act.cost_actions, info)
    return commit(new, "pool_action", "%s: %s" % (pool.name, info), info)
