"""What a source lets the player do with a resource (package 68; RULES/resources.md "Resources from sources").

rows(ch, pool) -> the actions as the window shows them; possible(ch, pool, act, back) -> how many points the action
can move now; sides(act, back) -> (gives, gets, points given per unit, points got per unit); read(ch, pool, rid) ->
(current, max or None = no maximum, name or the id) of "self", a sheet resource or "pool:<id>". Nothing changes
here: commands/pool_action_cmds.py does. The ratio works the same both ways (assumption, RULES).
"""
from wp.core import resource_types as rt
from wp.model import derived_view as dv
from wp.model import formulas as fx
from wp.model import pool_view as pv

POOL = "pool:"
SHEET = {"mana": dv.mana_pool, "spirit": dv.spirit_pool, "balance": dv.balance_pool, "bp": dv.bp_pool,
         "comfort": dv.comfort_pool}


def find(pool, aid):
    return next((a for a in pool.actions if a.aid == aid), None)


def resource_id(pool, rid):
    return POOL + pool.pid if rid in (rt.SELF, "") else rid


def read(ch, pool, rid):
    """None when the sheet has no such resource."""
    rid = resource_id(pool, rid)
    if rid in SHEET:
        p = SHEET[rid](ch)
        return p.current, p.max, rid
    p = next((x for x in ch.pools if POOL + x.pid == rid), None)
    if p is None:
        return None
    return pv.current(ch, p), (None if pv.counter(p) else pv.max_of(ch, p)), p.name


def amount(ch, act):
    return max(0, fx.safe_value(act.amount, ch))


def sides(act, back=False, ch=None):
    """One unit of a transfer = `ratio` points of the source for one point of the target (or for `gives` points)."""
    if not back and ch is not None and str(act.gives).strip():
        return act.source, act.target, 1, max(1, fx.safe_value(act.gives, ch))
    if back:
        return act.target, act.source, 1, act.ratio
    return act.source, act.target, act.ratio, 1


def possible(ch, pool, act, back=False):
    """The units a transfer can move now; spend: what is there; restore: what is missing (None = no limit)."""
    if act.kind != rt.TRANSFER:
        cur, top, _name = read(ch, pool, rt.SELF)
        return cur if act.kind == rt.SPEND else None if top is None else max(0, top - cur)
    gives, gets, per, plus = sides(act, back, ch)
    a, b = read(ch, pool, gives), read(ch, pool, gets)
    if a is None or b is None:
        return 0
    n = max(0, a[0]) // per
    if b[1] is None:
        return n
    room = max(0, b[1] - b[0])
    return min(n, -(-room // plus) if plus > 1 and not back and str(act.gives).strip() else room // plus)


def rows(ch, pool):
    out = []
    for a in pool.actions:
        sides_known = a.kind == rt.TRANSFER
        _n, _m, gives = (sides_known and read(ch, pool, a.source)) or (0, 0, "")
        _n, _m, gets = (sides_known and read(ch, pool, a.target)) or (0, 0, "")
        out.append({"id": a.aid, "kind": a.kind, "name": a.name, "back_name": a.back_name, "amount": amount(ch, a),
                    "both_ways": sides_known and a.both_ways, "ratio": a.ratio, "cost_actions": a.cost_actions, "rest": a.rest,
                    "gives": sides(a, False, ch)[3] if sides_known and str(a.gives).strip() else 0,
                    "source": gives, "target": gets, "possible": possible(ch, pool, a),
                    "possible_back": possible(ch, pool, a, True) if a.both_ways else 0})
    return tuple(out)


def info(ch):
    """{pool id: where, the source (name, record kind), counter, the ability that gives it, the action rows}."""
    givers = {p.pid: pv.giver(ch, p) for p in ch.pools}
    return {p.pid: {"where": p.where, "origin": pv.origin(ch, p), "counter": pv.counter(p), "icon": p.icon,
                    "feat": givers[p.pid].fid if givers[p.pid] is not None else "", "restore": p.restore, "idle": pv.idle(ch, p),
                    "auto": tuple((c, c not in p.auto_off) for c in p.auto),       # package 88
                    "actions": rows(ch, p)} for p in ch.pools}
