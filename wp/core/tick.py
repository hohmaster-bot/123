"""Zero-initiative phase (RULES/resources.md "Zero initiative phase").

After everyone acted:
  1. active statuses lose 1 duration (expired ones become inactive; inactive ones do not tick);
  2. balance restoration (forbidden while overload > 0) and the damage items of the tick (DoT statuses, the
     negative-HP state loss dying / resting) are applied in the order MOST FAVOURABLE for the player (package 22 A4):
     the order with the smallest overflow (OT, then pain) and then the highest final balance (assumption Q150: the
     owner's second example needs the overflow first). All orders are tried up to MAX_ORDER_ITEMS items, beyond that a
     greedy order (damages ascending, the regen tried at every place); a status with damage dice (per_tick_dice,
     package 44 P3) rolls them ONCE here (wp/core/dice.py) and the roll joins its fixed per_tick_hp as one damage item;
  3. heals per tick (heal statuses per_tick_hp > 0, the rule switch hp_regen_per_tick, and package 55: fast healing
     and regeneration, the effect targets fast_healing / regeneration of the sheet): owner rule "in the order best
     for the player with respect to OT": BOTH orders are computed (A: all heals after the balance items; B: all heals
     before them, so a creature healed to HP >= 0 is no longer losing the dying / resting HP) and the one with the
     smaller OT, then pain, then the higher balance, then the higher HP wins; a tie keeps A (no heal wasted at full
     HP). RULES/resources.md "Zero initiative phase", assumption Q398.
Overload counts down by 1 per tick after the regen check.
"""
import itertools
from dataclasses import dataclass, field, replace
from typing import Dict, Tuple

from wp.core import dice as dc
from wp.core import effects as ef
from wp.core.damage import DamagePart, Vitals, restore, take_hit
from wp.core.magic import balance_regen_blocked
from wp.core.statuses import NegativeTraits, hp_loss_per_tick
from wp.rules_data import rules as rd

MAX_ORDER_ITEMS = rd.ref("tick.max_order_items")   # all orders are tried up to this many balance items


@dataclass(frozen=True)
class TickState:
    vitals: Vitals
    statuses: Tuple[ef.Status, ...] = ()
    overload: int = 0
    balance_regen: int = 1             # derived.balance_regen(...)
    negative_state: object = None      # statuses.DYING / RESTING / STABILIZED / None
    traits: NegativeTraits = NegativeTraits()
    regen_blocked: bool = False        # a block_balance_regen effect is active (package 13 B)
    pools: Dict[str, int] = field(default_factory=dict)   # resource pool id -> current (package 13 C)
    heal_blocked: bool = False         # block_restore hp: no HP restore in this tick (package 14 F)
    hp_regen: int = 0                  # rule switch hp_regen_per_tick (package 14 G)
    overload_enabled: bool = True      # rule switch: False -> the overload never blocks regen (package 14 G)
    fast_healing: int = 0              # package 55: effect target fast_healing (HP per tick)
    regeneration: int = 0              # package 55: effect target regeneration (HP per tick)
    damage_taken: int = 0              # package 83 A4: joins every status that deals damage, once each


@dataclass(frozen=True)
class TickReport:
    steps: Tuple[str, ...]             # order of what happened
    expired: Tuple[str, ...]
    balance_gained: int
    regen_blocked: bool
    dot_damage: int
    healed: int
    cap_hits: int = 0                  # flagged DoT hits that reached HP (balance cap homerule)
    acted: Tuple[int, ...] = ()        # indexes of the statuses that acted in this tick (package 14 F)
    rolls: Tuple[str, ...] = ()        # the damage dice rolled in this tick, one line each (package 44 P3)
    paid: Tuple[Tuple[str, str, int], ...] = ()   # package 89B: (status, pool id, how much) of the payments in rounds
    heal_first: bool = False           # package 55: the heals went BEFORE the balance items (order B was better)


def zero_initiative(state, reductions=None):
    """Run one zero-initiative phase. Returns (new_state, TickReport)."""
    steps = []
    # 1) per-round payments (package 13 C), then durations. A status that cannot pay ends now and does
    #    not act in this tick (assumption Q84).
    paid, pools = ef.pay_all(state.statuses, state.pools)
    acted = tuple(i for i, s in enumerate(paid) if s.active and (s.duration != ef.TICKS or s.remaining > 0))
    acting = tuple(paid[i] for i in acted)
    new_statuses = ef.tick_all(paid)
    expired = tuple(a.name for a, b in zip(state.statuses, new_statuses) if ef.expired_now(a, b))
    steps.append("durations")

    # 2) balance items in the most favourable order (package 22 A4), then 3) heals
    v0 = state.vitals
    blocked = (state.overload_enabled and balance_regen_blocked(state.overload)) or state.regen_blocked
    overload = max(0, state.overload - 1)
    items = [("regen", state.balance_regen, None)] if not blocked else []
    rolled = {i: dc.roll(ef.tick_dice(s)) for i, s in enumerate(acting) if s.per_tick_dice}
    for i, s in enumerate(acting):
        amount = max(0, -ef.tick_hp(s)) + (rolled[i].total if i in rolled else 0)
        if amount > 0:                     # "damage taken": once per status, before resistance and DR (not the loss)
            items.append(("dot", amount + max(0, state.damage_taken), s))
    loss = hp_loss_per_tick(state.negative_state, state.traits)
    heal = heal_total(acting, state)
    after = _heals_after(v0, items, loss, heal, reductions)
    first = _heals_first(v0, items, loss, heal, reductions) if heal > 0 else None
    use_first = first is not None and _order_key(first[0]) < _order_key(after[0])
    v, dot, cap_hits, gained, healed = first if use_first else after
    steps.append("balance")
    steps.append("dot")

    new = replace(state, vitals=v, statuses=new_statuses, overload=overload, pools=pools)
    return new, TickReport(steps=tuple(steps), expired=expired, balance_gained=gained,
                           regen_blocked=blocked, dot_damage=dot, healed=healed, cap_hits=cap_hits, acted=acted,
                           rolls=tuple(dc.line(acting[i].sid or acting[i].name, r) for i, r in sorted(rolled.items())),
                           heal_first=use_first, paid=_paid(state.statuses, paid))


def _paid(before, after):
    """What was paid for a stretch of rounds: a status with pay_every that goes on after its payment."""
    return tuple((s.name, s.charge_source, s.charge_per_round) for s, now in zip(before, after)
                 if s.active and now.active and s.pay_every and s.charge_per_round and ef.rounds_to_pay(s) == 1)


def heal_total(acting, state):
    """The HP healed in this tick: heal statuses (per_tick_hp > 0), the rule switch hp_regen_per_tick, fast healing
    and regeneration (package 55); 0 under block_restore hp."""
    if state.heal_blocked:
        return 0
    return (sum(ef.tick_hp(s) for s in acting if s.per_tick_hp > 0) + max(0, state.hp_regen)
            + max(0, state.fast_healing) + max(0, state.regeneration))


def _healed(v, heal):
    return replace(v, hp=restore(v.hp, heal)) if heal > 0 else v


def _heals_after(v0, items, loss, heal, reductions):
    """Order A: the balance items, then the heals; the dying / resting loss counts when the HP stay below 0 after
    the damage and the heals of this tick (as before package 55)."""
    if loss > 0 and _hp_after(v0, items, heal, reductions) < 0:
        items = items + [("loss", loss, None)]
    v, dot, cap_hits, gained = _best(v0, items, reductions)
    healed = _healed(v, heal)
    return healed, dot, cap_hits, gained, healed.hp.current - v.hp.current


def _heals_first(v0, items, loss, heal, reductions):
    """Order B (package 55): the heals first; a creature healed to HP >= 0 loses no dying / resting HP."""
    v1 = _healed(v0, heal)
    if loss > 0 and v1.hp.current < 0:
        items = items + [("loss", loss, None)]
    v, dot, cap_hits, gained = _best(v1, items, reductions)
    return v, dot, cap_hits, gained, v1.hp.current - v0.hp.current


def _order_key(v):
    """Owner (package 55): the order best for the player with respect to OT: OT, then pain, then the balance, then HP."""
    return (v.trauma, v.pain, -v.balance.current, -v.hp.current)


def _apply(v, order, reductions):
    """Run the balance items in this order. Returns (vitals, dot damage, cap hits, balance gained)."""
    dot = cap_hits = gained = 0
    for kind, amount, s in order:
        if kind == "regen":
            before = v.balance.current
            v = replace(v, balance=restore(v.balance, amount))
            gained += v.balance.current - before
            continue
        dtype = s.dot_type if s is not None else "untyped"
        v, r = take_hit(v, [DamagePart(amount, dtype)], reductions if kind == "dot" else None)
        dot += r.hp_loss + r.temp_hp_loss + sum(a for _, a in r.absorbed)
        if s is not None and s.lowers_balance_cap and r.hp_loss > 0:
            cap_hits += 1
    return v, dot, cap_hits, gained


def _key(v):
    return (v.trauma, v.pain, -v.balance.current)


def _orders(items):
    if len(items) <= int(MAX_ORDER_ITEMS):
        return itertools.permutations(items)
    regen = [x for x in items if x[0] == "regen"]
    dmg = sorted((x for x in items if x[0] != "regen"), key=lambda x: x[1])
    if not regen:
        return [tuple(dmg)]
    return [tuple(dmg[:k] + regen + dmg[k:]) for k in range(len(dmg) + 1)]


def _best(v, items, reductions):
    best = None
    for order in _orders(items):           # the first best order wins a tie (the listed order first)
        out = _apply(v, order, reductions)
        if best is None or _key(out[0]) < _key(best[0]):
            best = out
    return best if best is not None else (v, 0, 0, 0)


def _hp_after(v, items, heal, reductions):
    """HP after the damage items and the heals of this tick (decides whether the negative-HP loss applies, as before)."""
    v, _, _, _ = _apply(v, items, reductions)
    return _healed(v, heal).hp.current
