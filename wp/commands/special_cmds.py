"""The press of a special attack or a maneuver of the list (package 80 Q529; package 83 C, RULES/combat.md "Special
attacks"): one command, one undo. 1) the price is checked: something missing = nothing happens; 2) paid; 3) in combat
the actions and the iteration; 4) what it gives. The rolls are written by the window (app/roll_text.py) from the sheet
as it was before the press."""
from dataclasses import replace

from wp.commands import reaction_cmds, shield_drop, status_cmds
from wp.commands.action_cmds import pay_press
from wp.commands.base import CommandError, command, commit
from wp.core import effects as ef
from wp.model import blocks as blk
from wp.model import counted
from wp.model import maneuver_view as mv
from wp.model import movement
from wp.model import pool_view as pv
from wp.model import press
from wp.model import records as rec
from wp.model import restores as rst
from wp.model import rule_set
from wp.model import special as spc
from wp.model import usage as us
from wp.model import weapon_props
from wp.model import press_status
from wp.rules_data import rules as rd

SOURCE = "special:"
ANY_ATTACKS = "any"                # give_status["attack_scope"] (package 84)
COUNTERS = ("balance", "spirit", "mana")
RESTORE_BLOCKED = "special_restore_blocked"


def _find(ch, mid):
    m = next((x for x in ch.maneuvers if x.mid == mid), None)
    if m is None:
        raise CommandError("no maneuver %r" % (mid,), "no_maneuver", values=(mid,))
    return m


def moves_iteration(m):
    sp = spc.of(m)
    if sp.no_advance or sp.auto_hit or sp.roll == spc.NO_ROLL:
        return False
    return sp.roll == spc.CMB or mv.counts_attack(m)


def _stance_names(ch, ids):
    titles = {f.fid: f.title or f.fid for f in ch.feats}
    return ", ".join(titles.get(i, i) for i in ids)


def _weapon_of(view, record):
    """The entry of the weapon pressed; "" = the first one it works with, else the first."""
    if record:
        got = next((w for w in view.weapons if w.record == record), None)
        if got is not None:
            return got
    return next((w for w in view.weapons if not w.need), view.weapons[0])


def check(ch, m, view, record=""):
    """Refuse what cannot be done now: no weapon for it, its level, its stance, its price."""
    if not view.weapons:
        raise CommandError("maneuver %s is not an attack that can be made now" % m.name, "maneuver_no_attack",
                           values=(m.name,))
    need = _weapon_of(view, record).need or next((int(r[len(mv.GROUP_LEVEL):]) for r in view.reasons
                                                  if r.startswith(mv.GROUP_LEVEL)), 0)
    if need:
        raise CommandError("%s needs level %d" % (m.name, need), "special_level", values=(m.name, need))
    if spc.NEEDS_STANCE in view.reasons:
        names = _stance_names(ch, spc.stance_needed(ch, m))
        raise CommandError("%s needs the stance %s" % (m.name, names), "special_stance", values=(m.name, names))
    for p in spc.prices(ch, m):
        if p.have < p.need:
            args = (p.name, p.need, p.have) if p.kind == "pool" else (p.need, p.have)
            raise CommandError("not enough %s: need %d, have %d" % (p.name or p.kind, p.need, p.have),
                               spc.SHORT + p.kind, values=args)
    if spc.COOLDOWN in view.reasons:
        raise CommandError("%s is on cooldown" % m.name, "special_cooldown", values=(m.name, m.usage.cooldown_current))


def pay(ch, m):
    """(character, info) with the price taken; the actions are not here."""
    info = {}
    for p in spc.prices(ch, m):
        info["paid_" + p.kind] = p.need
        if p.kind in COUNTERS:
            ch = rst.put(ch, p.kind, p.have - p.need)
        elif p.kind == "reactions":
            ch = reaction_cmds.spend(ch, p.need)
        elif p.kind == "pool":
            ch = rst.put(ch, rst.POOL + p.ref, p.have - p.need)
            info["paid_name"] = p.name
        else:
            done = replace(m, usage=replace(m.usage, charges_current=m.usage.charges_current - p.need))
            ch = replace(ch, maneuvers=tuple(done if x.mid == m.mid else x for x in ch.maneuvers))
    return _wait(ch, m.mid), info


def _wait(ch, mid):
    """The cooldown starts, with or without charges (package 84)."""
    out = []
    for x in ch.maneuvers:
        if x.mid == mid and x.usage is not None and x.usage.cooldown_rounds:
            x = replace(x, usage=replace(x.usage, cooldown_current=x.usage.cooldown_rounds))
        out.append(x)
    return replace(ch, maneuvers=tuple(out))


def _give_pool(ch, m, info):
    sp = spc.of(m)
    pool = spc.find_pool(ch, m, sp.give_pool)
    if pool is None or sp.give_amount <= 0:
        return ch
    if blk.restore_blocked(ch, rst.POOL + pool.pid):
        info["warnings"] = tuple(info.get("warnings", ())) + ((RESTORE_BLOCKED, pool.name),)
        return ch
    have = pv.current(ch, pool)
    new = have + sp.give_amount if pv.counter(pool) else max(have, min(pv.max_of(ch, pool), have + sp.give_amount))
    info["gave_name"], info["gave_pool"] = pool.name, new - have
    return rst.put(ch, rst.POOL + pool.pid, new)


def _give_status(ch, m, info):
    """The status on oneself: a new entry, or the same one again (renewed, never twice)."""
    entry = dict(spc.of(m).give_status)
    if not entry.get("name"):
        return ch
    scope = entry.pop("attack_scope", "")          # package 84: this group's attacks, or any
    if entry.get("attacks") and scope != ANY_ATTACKS and m.required_group:
        entry["attack_group"] = m.required_group
    stack = entry.pop("add_stack", False)          # package 85: pressed again = one stack more
    others = entry.pop("whom", "") == press_status.OTHERS       # package 99: the text and the timer, no number of the hero
    st = status_cmds._built(entry, (entry.get("full_ticks") or None) if others else None, others, SOURCE + m.mid)
    have = status_cmds._same(ch, st)
    info["gave_status"] = st.name
    if have is None or not have.active:
        ticks = st.full_ticks if st.duration == ef.TICKS else None
        return status_cmds._put_on(ch, st, ticks)[0]
    again = replace(st, sid=have.sid, active=True, remaining=st.full_ticks if st.duration == ef.TICKS else 0,
                    temp_hp_left=have.temp_hp_left, stacks=max(1, have.stacks) + 1 if stack else have.stacks)
    return replace(ch, statuses=tuple(again if s.sid == have.sid else s for s in ch.statuses))


def give(ch, m, info):
    sp = spc.of(m)
    ch = _give_pool(ch, m, info)
    if sp.give_balance_max > 0:            # first the maximum, so that the balance can reach it
        lost = rule_set.energy_lost(ch)
        back = min(lost, sp.give_balance_max)
        if back > 0:
            ch = replace(ch, energy_lost=ch.energy_lost - back)
            info["gave_balance_max"] = back
    if sp.give_balance > 0:
        before = ch.balance_current
        ch = rst.add(ch, "balance", sp.give_balance)
        info["gave_balance"] = ch.balance_current - before
    return _give_status(ch, m, info)


@command
def use_maneuver(ch, mid="", record="", targets=None, sids=()):
    """Press a special attack (or a maneuver of the list). record = the attack of the weapon it is made with; "" = the
    first that fits. targets (package 87A M7): the number asked for, remembered; one press, one price, one attack."""
    m = _find(ch, mid)
    view = mv.view_one(ch, m)
    check(ch, m, view, record)
    entry = _weapon_of(view, record)
    used = next((r for r in rec.records(ch) + rec.visible(ch) if r.rid == entry.record), None)     # the fist too
    pen = spc.penalty(ch, m, used) if moves_iteration(m) or spc.of(m).roll != spc.NO_ROLL else 0
    spent = spc.spent(ch, m)
    new, info = pay(ch, m)
    if targets is not None and spc.of(m).targets:
        n, most = int(targets), int(rd.const("special.max_targets", ch))
        if not 1 <= n <= most:
            raise CommandError("targets must be 1..%d" % most, "out_of_range", values=(n, 1, most), min=1, max=most)
        new = replace(new, target_counts=dict(new.target_counts, **{mid: n}))
        info["targets"] = n
    count = ch.iterative_count
    new, info = pay_press(new, press.of(m, press.attack(ch)), info)
    gid = m.required_group or (used.group if used is not None else None)
    if ch.in_combat and moves_iteration(m) and not counted.holds_series(ch, gid) and not spc.first_free(ch, m, used):
        count += 1
        new = replace(new, iterative_count=count)
    info.update(iterative=pen, count=count, spent=spent)
    if ch.in_combat and spc.of(m).roll != spc.NO_ROLL:     # counted before what it gives: not itself
        new = shield_drop.after(counted.after_attack(new, gid, hits=spc.of(m).roll == "" and not spc.of(m).auto_hit), used)
        new = weapon_props.shot(new, {entry.item} | ({entry.second.weapon} if entry.second is not None else set()))
        new = movement.attacked(new)
    new = movement.pressed(movement.used(new, mid), m, info)       # package 87A: after its numbers, before what it gives
    new = give(new, m, info)
    if sids:                           # package 87B: the damage thrown by the same press
        from wp.commands import strike_cmds
        new = strike_cmds.take(new, sids, info)
    if mv.FEAT_MISSING in view.reasons:
        info["warnings"] = tuple(info.get("warnings", ())) + (("special_feat", m.name),)
    return commit(new, "use_maneuver", "maneuver %s, iterative %d" % (m.name, pen), info)
