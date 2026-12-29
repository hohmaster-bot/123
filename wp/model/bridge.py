"""Bridge between the Character model and the core states (Vitals, RestState,
CasterState, TickState). Pure functions: build a core state, take one back.
"""
from dataclasses import replace

from wp.core import pain as pn
from wp.core import rest as rs
from wp.core import temp_hp as thp
from wp.core.damage import Absorber, Pool, Vitals
from wp.core.magic import CasterState
from wp.core.tick import TickState
from wp.model import blocks as blk
from wp.model import derived_view as dv
from wp.model import classes as klass
from wp.model import feat_marks as fm
from wp.model import pool_view as pv

OVERFLOW = "balance overflow"


POOL = "pool:"
ABSORBER = "absorber:"


def _absorber_pool(ch, name):
    if name == "mana":
        return dv.mana_pool(ch)
    if name.startswith(POOL):
        p = next(x for x in ch.pools if x.pid == name[len(POOL):])
        return Pool(pv.current(ch, p), pv.max_of(ch, p))
    return ch.resources[name]


def absorbers(ch):
    """((name, damage types), ...): Character.absorbers (every type) + the effects absorber:<resource> (note = the
    types, comma list; package 36, P2.9), in that order; an unknown resource is skipped."""
    out = [(n, ()) for n in ch.absorbers]
    for _src, e in blk.active_effects(ch):
        if e.target.startswith(ABSORBER):
            name = e.target[len(ABSORBER):]
            known = name == "mana" or name in ch.resources or (name.startswith(POOL) and any(
                p.pid == name[len(POOL):] for p in ch.pools))
            if known and name not in [n for n, _ in out]:
                out.append((name, tuple(t.strip() for t in e.note.split(",") if t.strip())))
    return tuple(out)


def to_vitals(ch):
    abs_ = tuple(Absorber(n, _absorber_pool(ch, n).current, types) for n, types in absorbers(ch))
    return Vitals(hp=dv.hp_pool(ch), balance=dv.balance_pool(ch), temp_hp=dv.temp_hp_total(ch),
                  absorbers=abs_, pain=0, trauma=ch.trauma)


def _spend_temp(ch, left):
    """What the damage left of the temp HP put back to their sources (core/temp_hp.py): the ones that do not add up lie over each other
    and lose the same, then the stacking ones in order. -> (temp, own spent, statuses)."""
    own = dv.temp_hp_own_left(ch)
    on = [s for s in ch.statuses if s.active and s.temp_hp_left]
    ones, more = [s for s in on if not thp.adds(s)], [s for s in on if thp.adds(s)]
    off, alone, adding = thp.spend(max(0, dv.temp_hp_total(ch) - left), [ch.temp_hp, own[0]] + [s.temp_hp_left for s in ones],
                                   [own[1]] + [s.temp_hp_left for s in more])
    (temp, _own, *left_ones), (own_more, *left_more) = alone, adding
    now = dict(zip([s.sid for s in ones + more], left_ones + left_more))
    spent = min(off, own[0]) + own[1] - own_more
    return temp, ch.temp_hp_spent + spent, tuple(
        replace(s, temp_hp_left=now[s.sid]) if s.sid in now and now[s.sid] != s.temp_hp_left else s for s in ch.statuses)


def from_vitals(ch, v, pain_source=OVERFLOW):
    """Write HP, balance, temp HP, absorbers, OT back; new pain becomes an entry."""
    mana, resources = ch.mana, dict(ch.resources)
    pools = ch.pools
    for a in v.absorbers:
        if a.name == "mana":   # the current only (the stored max is the base value)
            mana = replace(mana, current=a.current)
        elif a.name.startswith(POOL):
            pools = tuple(replace(p, current=a.current) if p.pid == a.name[len(POOL):] else p for p in pools)
        else:
            resources[a.name] = replace(resources[a.name], current=a.current)
    pain = pn.add(ch.pain, v.pain, pain_source) if v.pain else ch.pain
    temp, spent, statuses = _spend_temp(ch, v.temp_hp)
    return replace(ch, hp_current=v.hp.current, balance_current=v.balance.current, pools=pools,
                   temp_hp=temp, temp_hp_spent=spent, statuses=statuses, mana=mana, resources=resources, trauma=v.trauma, pain=pain)


STATUS_CHARGE = "status:"          # rest charge name for the charges kept on a status (rage 2/3)


def _status_charges(ch):
    """Charges kept on statuses go to the rest as ability charges: the short rest option
    "restore charges" and the long rest bring them back (buffs.md, package 8 R16)."""
    return tuple(rs.Charge(STATUS_CHARGE + s.sid, rs.ABILITY, s.charges)
                 for s in ch.statuses if s.charges is not None)


def to_rest(ch):
    stats = {n: Pool(a.current, a.score_max) for n, a in ch.abilities.items()}
    return rs.RestState(level=ch.level, hp=dv.hp_pool(ch), bp=dv.bp_pool(ch),
                        pain=ch.pain, spirit=dv.spirit_pool(ch), mana=dv.mana_pool(ch), mana_enabled=klass.mana_enabled(ch),
                        divine=klass.divine(ch), slots=dv.slot_pools(ch), resources=dict(ch.resources),
                        charges=ch.charges + _status_charges(ch),
                        stats=stats, trauma=ch.trauma, comfort=dv.comfort_pool(ch))


def from_rest(ch, s):
    abilities = {n: replace(a, damage=s.stats[n].max - s.stats[n].current)
                 for n, a in ch.abilities.items()}
    own = tuple(c for c in s.charges if not c.name.startswith(STATUS_CHARGE))
    back = {c.name[len(STATUS_CHARGE):]: c.pool for c in s.charges if c.name.startswith(STATUS_CHARGE)}
    statuses = tuple(replace(st, charges=back[st.sid]) if st.charges is not None and st.sid in back else st
                     for st in ch.statuses)
    return replace(ch, hp_current=s.hp.current, bp_current=s.bp.current,
                   pain=s.pain, spirit_current=s.spirit.current, mana=_cur(ch.mana, s.mana), **_slots_back(ch, s.slots),
                   resources=dict(s.resources), charges=own, abilities=abilities, statuses=statuses)


def _cur(stored, pool):
    """Write back the CURRENT only: the stored max stays the base value (effects "mana_max" / "slots:<n>" are
    added on read, package 16 A2)."""
    return replace(stored, current=pool.current)


def _slots_back(ch, slots):
    """-> the two stored slot fields. A typed circle keeps its pool; a circle of a class table (package 93) keeps
    only what is spent. Package 47: a circle the state does not hold (hidden by the rule set) is kept as it is."""
    out, spent, had = dict(ch.slots), dict(ch.slots_spent), dv.slot_pools(ch)
    for c, p in slots.items():
        if c in ch.slots:
            out[c] = _cur(ch.slots[c], p)
        elif c in had and p.current == had[c].current:
            continue                               # untouched: what is spent stays as stored
        elif p.max != p.current:
            spent[c] = p.max - p.current
        else:
            spent.pop(c, None)
    return {"slots": out, "slots_spent": spent}


def to_caster(ch):
    return CasterState(mana=dv.mana_pool(ch), balance=dv.balance_pool(ch), slots=dv.slot_pools(ch),
                       overload=ch.overload, pain=0, trauma=ch.trauma)


def from_caster(ch, c):
    pain = pn.add(ch.pain, c.pain, "spell: balance short") if c.pain else ch.pain
    return replace(ch, mana=_cur(ch.mana, c.mana), balance_current=c.balance.current, **_slots_back(ch, c.slots),
                   overload=c.overload, trauma=c.trauma, pain=pain)


def _negative(ch):
    """Package 64 (Q453): below 0 HP a tick always takes the HP of RULES; no state (an old file) counts as dying."""
    from wp.core import statuses as nst
    from wp.commands.base import negative_default_on
    if ch.negative_state is None and nst.in_negatives(ch.hp_current) and negative_default_on(ch):
        return nst.DYING
    return ch.negative_state


def to_tick(ch):
    from wp.model import sheet_targets as stg      # package 55: fast healing / regeneration of the sheet
    return TickState(vitals=to_vitals(ch), statuses=ch.statuses, overload=ch.overload,
                     balance_regen=dv.balance_regen(ch), negative_state=_negative(ch),
                     traits=fm.traits(ch), regen_blocked=blk.regen_blocked_by_effect(ch),
                     pools={p.pid: pv.current(ch, p) for p in ch.pools},
                     heal_blocked=blk.restore_blocked(ch, "hp"), hp_regen=ch.rules_settings.hp_regen_per_tick,
                     overload_enabled=ch.rules_settings.overload_enabled,
                     fast_healing=stg.value(ch, "fast_healing"), regeneration=stg.value(ch, "regeneration"),
                     damage_taken=stg.value(ch, stg.DAMAGE_TAKEN))


def from_tick(ch, t):
    """Statuses after the tick (expired ones inactive, their temp HP gone), then vitals.
    tick_all keeps the order and the number of entries."""
    temp, spent, hit = _spend_temp(ch, t.vitals.temp_hp)     # what ends now has taken its part of the damage
    statuses = tuple(after if not after.active else replace(after, temp_hp_left=before.temp_hp_left)
                     for before, after in zip(hit, t.statuses))
    base = replace(ch, statuses=statuses, temp_hp=temp, temp_hp_spent=spent)
    v = replace(t.vitals, temp_hp=dv.temp_hp_total(base))
    ch = from_vitals(base, v, pain_source="tick: balance overflow")
    pools = tuple(replace(p, current=t.pools.get(p.pid, p.current)) for p in ch.pools)
    return replace(ch, overload=t.overload, pools=pools)
