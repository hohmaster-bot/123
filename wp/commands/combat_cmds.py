"""Combat commands: damage_to_balance, cast_spell, add_status, tick (a hit: hit_cmds.py)."""
from dataclasses import replace

from wp.commands import action_cmds, cast_more, changes, press_cmds, status_temp
from wp.commands.base import REGISTRY, CommandError, command, commit
from wp.core import damage as dm
from wp.core import effects as ef, formula as fm
from wp.core import magic as mg
from wp.core import tick as tk
from wp.model import bridge, counted
from wp.model import sheet_targets as stg
from wp.model import derived_view as dv
from wp.model import ids
from wp.model import movement
from wp.model import formulas as fx
from wp.model import blocks as blk
from wp.model import pool_view as pv
from wp.model import cast_time
from wp.model import restores as rst
from wp.model import usage as us
from wp.model import spell_view as sv
from wp.model import stance_view as stv
from wp.model import rule_set
from wp.rules_data import rules as rd


def _negative_hp(before, after):
    """Rule switch at_negative_hp (package 36): when HP falls below 0 a "status:<id>" value activates that status of
    the character (e.g. confused instead of dying); "dying" / "nothing" change nothing here (dying stays by hand)."""
    from wp.model import switches as sw
    if not (before.hp_current >= 0 > after.hp_current):
        return after
    v = sw.value(after, "at_negative_hp")
    if not v.startswith("status:"):
        return after
    sid = v[len("status:"):]
    st = next((s for s in after.statuses if s.sid == sid), None)
    if st is None or st.active:
        return after
    try:
        new, started = _start(after, st)
    except CommandError:
        return after
    return _put_status(new, started)


@command
def damage_to_balance(ch, amount=0):
    """Empty-hand parry (owner): the enemy roll landed in the parry layer; the player types the damage.
    It goes straight to the balance: HP untouched, no percent/DR. Overflow -> OT +1 pain.
    In combat the balance cap drops by 1 if the balance really lost points."""
    v, rep = dm.balance_hit(bridge.to_vitals(ch), int(amount))
    new = bridge.from_vitals(ch, v, pain_source="balance damage overflow")
    if ch.in_combat and rep.balance_loss > 0:
        new = replace(new, balance_cap_hits=new.balance_cap_hits + 1)
    return commit(new, "damage_to_balance", "balance -%d, OT +%d, pain +%d" % (
        rep.balance_loss, rep.overflow, rep.pain_added), {"report": rep})


def _cantrip_charge(ch, circle, from_item):
    """Package 51 (RULES/classes.md "5 cantrips a day = 5 charges"): a cast of circle 0 spends one charge of the class
    cantrip ability (ClassInfo.cantrip_charge "feat:<id>"; refused at 0 by spend_charge). Returns (character, left)."""
    from wp.commands.base import REGISTRY
    from wp.model import classes as klass
    ci = klass.info(ch)
    ref = ci.cantrip_charge if ci is not None else ""
    if int(circle) != 0 or from_item or not ref.startswith("feat:"):
        return ch, None
    fid = ref[len("feat:"):]
    if not any(f.fid == fid for f in ch.feats):
        return ch, None
    r = REGISTRY["spend_charge"](ch, owner_kind="feat", owner_id=fid)
    return r.state, r.info.get("left")


WARNINGS = ()                                # package 54: the short cast warning (cast_short) is gone (refused)


def _refuse_short(state, cost):
    """Package 54 (owner decision 2, the owner's exception to "warn, never block": "Esli many ne hvataet, kast nevozmozhno
    ispol'zovat'. Dolzhno pisat' <<ne hvataet many>>"; package 53 "warn and spend to 0" reverted, Q392 closed): a cast
    the character cannot pay is refused, nothing is spent."""
    if state.mana.current < cost.mana:
        raise CommandError("not enough mana: need %d, have %d" % (cost.mana, state.mana.current), "not_enough_mana",
                           values=(cost.mana, max(0, state.mana.current)))
    if cost.slot_circle is not None:
        p = state.slots.get(cost.slot_circle)
        if p is None or p.current < 1:
            raise CommandError("no slot of circle %d" % cost.slot_circle, "no_slot_circle",
                               values=(cost.slot_circle,))


def _metamagic(ch, fid, up):
    """Package 54 (owner decision 3): the metamagic feat and the circles it adds (a Heighten-like feat: the chosen
    rise between its circle_up and circle_up_max). Refused: no such feat / no metamagic / a rise out of its range."""
    f = next((x for x in ch.feats if x.fid == fid), None)
    m = getattr(f, "metamagic", None)
    if m is None:
        raise CommandError("no metamagic feat %r" % (fid,), "no_metamagic", values=(fid,))
    if not stv.reached(ch, f):
        raise CommandError("%s works from level %d" % (f.title, f.class_level), "ability_level",
                           values=(f.title, f.class_level))
    top = max(int(m.circle_up), int(m.circle_up_max))
    n = int(m.circle_up) if up is None else int(up)
    if not int(m.circle_up) <= n <= top:
        raise CommandError("metamagic rise must be %d..%d" % (m.circle_up, top), "out_of_range",
                           values=(n, m.circle_up, top))
    return n


@command
def cast_spell(ch, circle=1, cast_actions=None, mana_cost=None, from_item=False,
               overload=None, penalty_balance=0, spid="", metamagic="", metamagic_up=None, on_self=(),
               self_ticks=None, self_end="", actions=None, ticks=(), stored="", on_creatures=(), rows=(), calls=None):
    """Cast: mana/slot, balance, overload (formula or typed value), concentration DC.
    mana_cost None = the circle table (magic.CIRCLE_MANA). Mage, circle 1+: the armor spell penalty
    (spell_view) is added; penalty_balance = the part of it paid with balance (the rest with mana).
    Mage: cost + penalty above the mana level (= level) -> refused (package 10, Q49).
    Package 51: spid = a spell of the character (its circle is cast; the journal names it); circle 0 spends the class
    cantrip charge (refused at 0). Package 53 (owner, Q383 was wrong): an effect "spell_armor_penalty_free" > 0 (Magiya
    v dospekhah, in the focus armor) removes only the extra cost of the armor (the armor spell penalty); the normal
    circle cost (mana / slot and balance) is paid as usual.
    Package 54 (owner decision 3): metamagic = a metamagic feat id: the spell is cast metamagic_up (default: the feat's
    circle_up) circles higher, its mana cost + magic.metamagic_mana_per_circle per circle (RULES/spells.md
    "Metamagic"); a slot caster spends a slot of the raised circle; the mana level limit applies to the raised cost.
    Decision 2: not enough mana / no slot = refused, nothing spent ("Ne hvataet many" with the numbers).
    Package 75 (owner): on_self = the statuses that start on the caster in the SAME command (one record, one undo): an
    index = that row of the spell's status block, {"entry", "source"} = a ready status (a spell of the catalog the
    character has not learned); self_ticks / self_end = the end the player picked. The cost is paid whatever the
    status does: a status that cannot start is a warning.
    Package 83 B: in combat the cast spends its actions: actions = typed for this cast only, else the number of the
    spell, else its casting time (model/cast_time.py; cast_actions = typed by the caller): a reaction, or nothing and a word.
    Package 91: ticks may change the price and keep the spell in a thing; stored = the status that holds this spell: it is
    let out for one action, without mana, balance and overload (cast_more.py).
    Package 95: on_creatures = the ids of the own creatures that get the statuses `rows` of the spell too; one price.
    calls = the creatures it calls: {"entry", "count", "rounds"}."""
    if actions is not None and int(actions) < 0:
        raise CommandError("actions below 0", "out_of_range", values=(actions, 0, None), min=0)
    other, sp = "", None                       # package 80: what a cast spends instead of mana
    if spid:
        sp = next((s for s in ch.spells if s.spid == spid), None)
        if sp is None:
            raise CommandError("no spell %r" % (spid,), "no_spell", values=(spid,))
        circle = sp.circle
        other = sp.use_cost
        if mana_cost is None and sp.mana_cost is not None:     # package 53: the own cost of the spell (Edit)
            mana_cost = sp.mana_cost
    if not mg.valid_circle(circle):
        raise CommandError("circle must be 0..%d" % mg.CIRCLES[-1], "circle_out_of_range", values=(mg.CIRCLES[-1],),
                           circle=circle)
    up = 0
    if metamagic:
        up = _metamagic(ch, metamagic, metamagic_up)
        per = int(rd.const("magic.metamagic_mana_per_circle", ch))
        mana_cost = (mg.circle_mana(circle) if mana_cost is None else int(mana_cost)) + up * per
        circle = int(circle) + up
        if not mg.valid_circle(circle):
            raise CommandError("circle must be 0..%d" % mg.CIRCLES[-1], "circle_out_of_range",
                               values=(mg.CIRCLES[-1],), circle=circle)
    why = blk.action_block_reasons(ch, "spell_cast")
    if why:
        raise CommandError("casting is blocked by %s" % ", ".join(why), "casting_blocked", values=", ".join(why))
    caster = rule_set.caster(ch)              # Godbound: a slot caster casts with mana (package 47)
    if caster is None and not from_item:
        raise CommandError("character is not a caster", "character_not_caster")
    mana_cost = mg.circle_mana(circle) if mana_cost is None else int(mana_cost)
    if int(circle) > 0:
        mana_cost = max(0, mana_cost + stg.value(ch, "spell_cost"))   # effect target spell_cost (package 17)
    if other:                                  # RULES/spells.md "Another cost": only the metamagic surcharge stays mana
        mana_cost, caster = up * int(rd.const("magic.metamagic_mana_per_circle", ch)), mg.MAGE
    extra = 0
    if caster == mg.MAGE and not from_item and (not other or mana_cost):
        if int(circle) > 0 and not sv.all_free(ch):   # package 53 (Q383): the focus armor adds nothing
            extra = sv.mana_penalty(ch)
        why = sv.over_limit(ch, mana_cost, extra)
        if why:
            raise CommandError(why, "over_mana_level")
    pb = int(penalty_balance)
    if pb < 0 or pb > extra:
        raise CommandError("penalty paid with balance must be 0..%d" % extra, "penalty_paid_balance_must", values=(extra,))
    c0 = None if rule_set.slots_forbidden(ch) else ch.slots.get(0)
    typed = actions if cast_actions is None else cast_actions
    x = cast_time.overload_actions(sp) if typed is None else int(typed)
    cost = mg.cast_cost(caster or mg.MAGE, circle, x, mana_cost,
                        circle0_slots=c0.max if c0 else 0, from_item=from_item, overload=overload,
                        extra_mana=extra - pb, extra_balance=pb)
    cost = replace(cost, overload=max(0, cost.overload + stg.value(ch, "spell_overload")))   # package 17
    cost = cast_more.cost_of(ch, ticks, circle, cost) if not stored else cast_more.free(ch, stored, spid)       # package 91
    if not ch.in_combat:                       # owner 29 Dec 21:29: outside a fight a cast adds no overload
        cost = replace(cost, overload=0)
    _refuse_short(bridge.to_caster(ch), cost)           # package 54 (owner decision 2): refused, nothing spent
    paid, left = (ch, None) if other or stored else _cantrip_charge(ch, circle, from_item)
    state, res = mg.cast(bridge.to_caster(paid), cost)
    new = bridge.from_caster(paid, state)
    if not ch.rules_settings.overload_enabled:     # rule switch: the overload counter is not applied (pkg 14 G)
        new = replace(new, overload=ch.overload)
    summary = "%scircle %d: mana -%d, balance -%d, overload +%d" % (
        (spid + " ") if spid else "", circle, cost.mana, cost.balance, cost.overload)
    if res.concentration_dc:
        summary += ", concentration DC %d" % res.concentration_dc
    info = {"cost": cost, "paid": cost, "result": res, "penalty": extra, "circle": circle}
    if other and not stored:
        new, spent = cast_more.pay_other(new, spid, other)
        info["other"] = spent            # ("charges" / "pool", the name of the resource, how many)
        summary += ", %s -%d" % (spent[1] or spent[0], spent[2])
    if metamagic:
        info["metamagic"] = {"fid": metamagic, "up": up}
        summary += ", metamagic %s +%d" % (metamagic, up)
    if left is not None:
        info["cantrips_left"] = left
    longer = cast_more.longer(ch, sp, stored, cast_actions, actions)       # "1 round": the creatures come when it is finished
    waits, begun = {}, new
    new, names, warnings = cast_more.on_self(new, spid, on_self, self_ticks, self_end)
    if names and longer:                       # package 102, C1 (Q725): so does what the hero casts on himself
        new, waits = begun, {"rows": list(on_self), "ticks": self_ticks, "end": self_end}
    if names:
        info["starts" if longer else "on_self"] = ", ".join(names)
        summary += ", on self: %s" % ", ".join(names)
    if calls:
        new, names = cast_more.call(new, calls) if not longer else (new, cast_more.call(new, calls)[1])
        info["comes" if longer else "calls"] = ", ".join(names)
        summary += ", calls: %s" % ", ".join(names)
    if on_creatures:
        new, names, more = cast_more.on_creatures(new, spid, on_creatures, rows)
        info["on_creatures"], warnings = ", ".join(names), tuple(warnings) + tuple(more)
        summary += ", on creatures: %s" % info["on_creatures"]
    from wp.model import classes as klass
    warnings = tuple(warnings) + klass.low_stat(ch, circle)        # package 93
    if warnings:
        info["warnings"] = warnings
    new, info = cast_more.pay_time(new, sp, info, stored, cast_actions, actions, calls, waits)      # package 83 B, queue task 40
    new = press_cmds.cast_ticks(new, ticks, circle, info)      # package 87A2: "for this spell" of the abilities
    new = cast_more.after(new, ticks, circle, sp, info, stored)
    if sp is not None:                         # package 87B: a spell with a roll to hit is an attack of the row
        from wp.model import throws
        new, info = throws.after(new, sp.hit, sp.counts_attack, info)
    new = movement.pressed(new, sp, info)      # package 87A M3
    return commit(new, "cast_spell", summary, info)


@command
def resolve_spell_failure(ch, failed=False):
    """The player rolled the armor spell failure chance (the app rolls nothing). failed: mode "cancel"
    -> the spell is not cast (resources stay spent, see OPEN_QUESTIONS); "zero_balance" -> the spell
    works and the balance drops to 0 as an extra cost."""
    mode = sv.failure_mode(ch)
    if not failed:
        return commit(ch, "resolve_spell_failure", "no failure", {"cast": True, "mode": mode})
    if mode == sv.ZERO_BALANCE:
        return commit(replace(ch, balance_current=0), "resolve_spell_failure",
                      "failure: spell works, balance %d -> 0" % ch.balance_current, {"cast": True, "mode": mode})
    return commit(ch, "resolve_spell_failure", "failure: spell not cast", {"cast": False, "mode": mode})


@command
def spend_balance(ch, n=0):
    """Pay balance for a maneuver or ability (a payment, not damage: the cap does not drop)."""
    n = int(n)
    if n < 0 or n > max(0, ch.balance_current):
        raise CommandError("not enough balance: need %d, have %d" % (n, ch.balance_current), "not_enough_balance_need", values=(n, ch.balance_current))
    return commit(replace(ch, balance_current=ch.balance_current - n), "spend_balance", "balance -%d" % n)


@command
def pay_hp_cost(ch, amount=0):
    """HP cost of an ability (package 9 C): paid from the CURRENT balance first (HP untouched); the
    part over the balance -> OT and +1 pain like damage_to_balance; never lowers the balance cap."""
    v, rep = dm.balance_hit(bridge.to_vitals(ch), int(amount))
    new = bridge.from_vitals(ch, v, pain_source="HP cost overflow")
    return commit(new, "pay_hp_cost", "HP cost %d: balance -%d, OT +%d, pain +%d" % (
        int(amount), rep.balance_loss, rep.overflow, rep.pain_added), {"report": rep})


def _start(ch, st, ticks=None):
    """Activate a status entry: refusals, charge, full duration, one-shot part. A status has NO cost of its
    own (buffs.md, Q69): the ability or spell that creates it pays.
    Returns (new character, the started status). The status is NOT yet placed in ch.statuses.
    Package 44 (Q286): an ACTIVE status with refresh_on_reuse is started again: the full duration, a charge if it has
    charges, its one-shot part again (temp HP never stack with its own: they go up to the amount, not over it)."""
    if st.source.startswith("feat:"):          # package 83 A8: the status of an ability of a higher level
        f = next((x for x in ch.feats if x.fid == st.source[len("feat:"):]), None)
        if f is not None and not stv.reached(ch, f):
            raise CommandError("%s works from level %d" % (f.title, f.class_level), "ability_level",
                               values=(f.title, f.class_level))
    if st.active and st.refresh_on_reuse:
        return _refresh(ch, st, ticks)
    if st.active:
        raise CommandError("status %s is already active" % st.name, "status_already_active", values=(st.name,))
    if st.strike:                              # package 87A: a switch of the damage pays at the throw
        from wp.commands import action_cmds
        turn = int(st.strike.get("turn_actions") or 0)      # queue task 65: switching it on is a swift action
        ch = action_cmds.spend_actions(ch, turn).state if turn and ch.in_combat else ch
        return ch, replace(st, active=True)
    if not ef.can_activate(st):
        raise CommandError("no charges left: %s" % st.name, "no_charges_left", values=(st.name,))
    cost = 1
    if st.charge_per_round > 0:
        # package 14 A (Q83/Q91): the activation pays the FIRST round; every tick pays the next one
        n = st.charge_per_round
        if st.charge_source == ef.OWN:
            if st.charges is None or st.charges.current < n:
                raise CommandError("not enough charges for %s: need %d per round, have %d" % (
                    st.name, n, st.charges.current if st.charges is not None else 0), "not_enough_charges_need", values=(
                    st.name, n, st.charges.current if st.charges is not None else 0))
            cost = n                       # instead of the usual single charge
        else:
            pool = next((p for p in ch.pools if p.pid == st.charge_source), None)
            if pool is None:
                raise CommandError("status %s pays from pool %r, which does not exist" % (st.name, st.charge_source), "status_pays_from_pool", values=(st.name, st.charge_source))
            have = pv.current(ch, pool)
            if have < n:
                raise CommandError("not enough %s for %s: need %d per round, have %d" % (pool.name, st.name, n, have), "not_enough_need_per", values=(pool.name, st.name, n, have))
            ch = replace(ch, pools=tuple(replace(p, current=have - n) if p.pid == pool.pid else p for p in ch.pools))
    started = ef.activate(st, ticks, cost)
    if started.duration == ef.TICKS and started.remaining <= 0:
        raise CommandError("status %s lasts N ticks: give the number of ticks (> 0)" % st.name, "status_lasts_n_ticks", values=(st.name,))
    ch, started = status_temp.start(ch, started)      # the one-time part (packages 14 F, 73) and its temporary HP (queue task 40)
    if not ef.holds_temp_hp(started):
        ch = replace(ch, temp_hp=ef.apply_one_shot(started, ch.temp_hp))
    if started.duration == ef.INSTANT:
        started = ef.deactivate(started)   # applied once; the entry stays in the container
    return ch, started


def _refresh(ch, st, ticks=None):
    if not ef.can_activate(st):
        raise CommandError("no charges left: %s" % st.name, "no_charges_left", values=(st.name,))
    again = ef.activate(replace(st, active=False), ticks)
    return status_temp.start(ch, again)


def _put_status(ch, st):
    return replace(ch, statuses=tuple(st if s.sid == st.sid else s for s in ch.statuses))


def _find(ch, sid):
    st = next((s for s in ch.statuses if s.sid == sid), None)
    if st is None:
        raise CommandError("no status with id %r" % (sid,), "no_status_id", values=(sid,))
    return st


@command
def add_status(ch, status=None, ticks=None, active=False):
    """Add a status to the container (from the catalog or by hand). A new entry starts INACTIVE
    unless active=True; then it is started like activate_status (charge, cost, duration)."""
    if status is None:
        raise CommandError("no status given", "no_status_given")
    try:
        fx.validate_effects(status.effects)     # formula values are checked when added (package 14 C)
    except fm.FormulaError as e:
        raise CommandError("bad effect formula in %s: %s" % (status.name, e), "bad_effect_formula", values=(status.name, e))
    from wp.commands.edit_cmds import check_dice
    check_dice(status.per_tick_dice)              # package 44 P3: a bad dice text is refused with a message
    bad = [r for r in status.per_tick_restore if not rst.valid(r)]
    if bad:
        raise CommandError("unknown per-tick restore resources: %s (use mana, spirit, balance, pool:<id>)" % ", ".join(bad), "unknown_per_tick_restore", values=", ".join(bad))
    if status.sid and any(s.sid == status.sid for s in ch.statuses):
        raise CommandError("a status with id %r is already on the sheet" % (status.sid,), "status_id_already_sheet", values=(status.sid,))
    st = status
    if not st.sid:                     # the program makes the stable id from the name (D7)
        st = replace(st, sid=ids.make_id(st.name, (s.sid for s in ch.statuses)))
    if ticks is not None and not st.full_ticks:
        st = replace(st, full_ticks=int(ticks))
    st = ef.deactivate(st)
    if active:
        ch, st = _start(ch, st, ticks)
    new = replace(ch, statuses=ch.statuses + (st,))
    return commit(new, "add_status", "status %s added (%s)" % (st.name, "active" if st.active else "inactive"))


@command
def activate_status(ch, sid="", ticks=None):
    """Start an inactive status: one charge is spent (if it has charges) and it runs its full duration."""
    st = _find(ch, sid)
    ch2, started = _start(ch, st, ticks)
    info = changes.info(ch, ch2, st.one_shot)
    new = _put_status(movement.pressed(ch2, movement.of_source(ch, st.source), info), started)     # package 87A M3
    return commit(new, "activate_status", "status %s active" % st.name, info)


@command
def set_status_duration(ch, sid="", remaining=0):
    """Set the ticks left of an N-ticks status by hand (buffs.md [OWNER pkg 8]: long effects are not
    simulated; the player lowers them by ticks or by hand). 0 or less ends it (inactive, entry stays)."""
    st = _find(ch, sid)
    if st.duration != ef.TICKS:
        raise CommandError("status %s has no tick duration" % st.name, "status_has_no_tick", values=(st.name,))
    remaining = int(remaining)
    if remaining <= 0:
        return commit(_put_status(ch, ef.deactivate(st)), "set_status_duration", "status %s ended" % st.name)
    return commit(_put_status(ch, replace(st, remaining=remaining)), "set_status_duration",
                  "status %s: %d ticks" % (st.name, remaining))


@command
def set_status_attacks(ch, sid="", left=0):
    """The attacks still to come of a status for N attacks, by hand (package 84): any whole number, 0 ends it."""
    st = _find(ch, sid)
    n = int(left)
    if n < 0 or not st.attacks:
        raise CommandError("no number of attacks: %d" % n, "status_attacks_range")
    new = ef.deactivate(st) if n == 0 else replace(st, attacks_used=st.attacks - n)
    return commit(_put_status(ch, new), "set_status_attacks", "status %s: %d attacks left" % (st.name, n))


@command
def set_status_stacks(ch, sid="", stacks=1):
    """How many times the status hangs (package 81, RULES/buffs.md "Stacks"): 1 ... effect.status_stacks_max, the row
    of numbers of its right-click menu. Ending the status forgets the number."""
    st = _find(ch, sid)
    n, most = int(stacks), int(rd.const("effect.status_stacks_max"))
    if not (0 if ef.counts_events(st) else 1) <= n <= most:
        raise CommandError("stacks must be 1..%d" % most, "status_stacks_range", values=(most,))
    return commit(_put_status(ch, replace(st, stacks=n)), "set_status_stacks", "status %s x%d" % (st.name, n))


@command
def remove_status(ch, sid=""):
    """End an active status now (narrative reasons): inactive, time cleared; the entry stays."""
    st = _find(ch, sid)
    if not st.active:
        raise CommandError("status %s is not active" % st.name, "status_not_active", values=(st.name,))
    return commit(_put_status(ch, ef.deactivate(st)), "remove_status", "status %s ended" % st.name)


@command
def delete_status(ch, sid=""):
    """Remove the entry from the container entirely (by hand)."""
    st = _find(ch, sid)
    return commit(replace(ch, statuses=tuple(s for s in ch.statuses if s.sid != sid)), "delete_status",
                  "status %s deleted" % st.name)


@command
def set_status_hidden(ch, sid="", value=True):
    """Display only: a hidden status still gives effects and ticks."""
    st = _find(ch, sid)
    return commit(_put_status(ch, replace(st, hidden=bool(value))), "set_status_hidden",
                  "status %s hidden %s" % (st.name, "on" if value else "off"))


@command
def set_status_favorite(ch, sid="", value=True):
    st = _find(ch, sid)
    return commit(_put_status(ch, replace(st, favorite=bool(value))), "set_status_favorite",
                  "status %s favorite %s" % (st.name, "on" if value else "off"))


@command
def set_status_standing(ch, sid="", value=""):
    """Display only (package 87B): does the status stay in sight when it is off: "yes" / "no", "" = the default by its source."""
    st = _find(ch, sid)
    if value not in ("", "yes", "no"):
        raise CommandError("standing: yes / no / empty", "not_found", values=("standing", value))
    return commit(_put_status(ch, replace(st, standing=value)), "set_status_standing",
                  "status %s standing %s" % (st.name, value or "default"))


@command
def tick(ch, reductions=None):
    """Zero-initiative phase: durations, balance, DoT, overload -1."""
    t, rep = tk.zero_initiative(bridge.to_tick(ch), reductions)
    new = rst.per_tick(bridge.from_tick(ch, t), rep.acted)     # restore by effect (package 14 F)
    new = us.tick_cooldowns(new)                               # cooldowns -1 (package 14 B)
    new = replace(new, iterative_count=0)                      # a new round: the iterative series starts again (pkg 16 C)
    new = replace(new, reactions_current=None)                 # a new round: reactions back to max (pkg 22 A2)
    new = replace(new, actions_current=None)                   # and the actions (package 26 A)
    new = movement.new_round(new)                              # and the movements (package 87A)
    new = action_cmds.round_start(new)                         # what hangs takes its actions (package 87C)
    new, gone = counted.new_round(new)                         # 'only in this round' (package 84)
    if ch.in_combat:
        new = replace(new, combat_round=ch.combat_round + 1)   # the next round starts (journal, package 14 H)
    if ch.in_combat and rep.cap_hits:
        new = replace(new, balance_cap_hits=new.balance_cap_hits + rep.cap_hits)
    from wp.commands import beast_cmds, creature_cmds
    from wp.model import summons
    new = beast_cmds.turn(new)                                 # what comes by itself (package 94B)
    new = creature_cmds.round_over(new)                        # their statuses, actions, row of attacks (package 89A)
    new, ended = summons.tick(new)                             # summons lifetime (package 48, RULES/summons.md)
    from wp.model import actives
    new = actives.drop_marks(new)                              # package 49: the field mark drops at overload 0
    new, done = cast_more.go_on(new)                           # the rest of a cast of one round (package 99)
    return commit(new, "tick", "balance +%d, dot %d, heal %d, expired %s" % (
        rep.balance_gained, rep.dot_damage, rep.healed, ",".join(rep.expired + ended + gone) or "-"),
        {"report": rep, "dice": rep.rolls, "summons_ended": ended, **done})
