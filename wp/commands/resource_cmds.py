"""Resource commands: restore, set_value, set_temp_hp, short_rest, long_rest, spend_bp, add_injury."""
from dataclasses import replace

from wp.commands.base import CommandError, command, commit
from wp.core import damage as dm
from wp.core import effects as ef
from wp.core import injuries as inj
from wp.core import rest as rs
from wp.commands import pool_cmds as pools
from wp.commands.gear_cmds import LONG, SHORT, switch_off_items
from wp.model import bridge
from wp.model import creature_live as cl
from wp.model import derived_view as dv
from wp.model import blocks as blk
from wp.model import feat_marks as fm
from wp.model import ids
from wp.model import restores as rst
from wp.model import sheet_targets as stg
from wp.model import usage as us

# resource name -> (read pool, write current)
_SCALAR = {
    "hp": (dv.hp_pool, "hp_current"),
    "balance": (dv.balance_pool, "balance_current"),
    "bp": (dv.bp_pool, "bp_current"),
    "comfort": (dv.comfort_pool, "comfort_current"),
    "spirit": (dv.spirit_pool, "spirit_current"),
}
_POOLS = ("mana",)


def _get(ch, name):
    if name in _SCALAR:
        return _SCALAR[name][0](ch)
    if name == "mana":
        return dv.mana_pool(ch)          # with the effect "mana_max" (package 16 A2)
    if name in ch.resources:
        return ch.resources[name]
    raise CommandError("unknown resource: %r" % (name,), "unknown_resource", values=(name,))


def _put(ch, name, pool):
    if name in _SCALAR:
        return replace(ch, **{_SCALAR[name][1]: pool.current})
    if name == "mana":
        return replace(ch, mana=replace(ch.mana, current=pool.current))
    res = dict(ch.resources)
    res[name] = pool
    return replace(ch, resources=res)


@command
def restore(ch, resource="hp", amount=0):
    """Gameplay restore: never above max (an over-max value is kept)."""
    if amount < 0:
        raise CommandError("amount must be >= 0", "amount_must_0")
    if resource == "hp" and blk.action_block_reasons(ch, "heal"):
        raise CommandError("healing is blocked by %s" % ", ".join(blk.action_block_reasons(ch, "heal")), "healing_blocked", values=", ".join(blk.action_block_reasons(ch, "heal")))
    if blk.restore_blocked(ch, resource):
        raise CommandError("restoring %s is blocked by %s" % (resource, ", ".join(blk.restore_block_reasons(ch, resource))), "restoring_blocked", values=(resource, ", ".join(blk.restore_block_reasons(ch, resource))))
    if resource == "hp":               # owner decision 3: every heal by the button is positive energy (heal_percent)
        from wp.model import switches as sw
        amount = fm.healed(ch, sw.percent(amount, sw.value(ch, "heal_percent")))      # queue task 65: a feat adds to it
    before = _get(ch, resource)
    after = dm.restore(before, amount)
    return commit(_put(ch, resource, after), "restore", "%s %d -> %d" % (
        resource, before.current, after.current))


@command
def set_value(ch, resource="hp", value=0):
    """Manual set: no clamp above; over max is flagged (derived: current > max). Owner (package 27, review 5 F19):
    no negative value by hand for balance, mana, spirit and the other resources; HP may go below zero (the rules
    have negative HP)."""
    if value < 0 and resource != "hp":
        raise CommandError("%s cannot be set below 0" % resource, "out_of_range", values=(value, 0, None), min=0,
                           max=None, parameter="value")
    after = dm.set_value(_get(ch, resource), value)
    return commit(_put(ch, resource, after), "set_value", "%s = %d%s" % (
        resource, after.current, " (over max)" if after.over_max else ""))


@command
def set_temp_hp(ch, value=0):
    """Temp HP "by button" (resources.md [OWNER]): set by hand, live until the short rest."""
    if value < 0:
        raise CommandError("temp HP cannot be negative", "temp_hp_cannot_negative")
    return commit(replace(ch, temp_hp=int(value)), "set_temp_hp", "temp HP (button) = %d" % int(value))


@command
def spend_bp(ch, n=1, restore_only=""):
    """Spend BP by hand (BP above max is ordinary BP). restore_only "long_rest" (package 37, Adrenaline): these BP
    come back only by the long rest (the short rest leaves them missing)."""
    if n < 0 or ch.bp_current < n:
        raise CommandError("not enough BP", "not_enough_bp")
    if restore_only not in ("", LONG_REST_ONLY):
        raise CommandError("restore_only must be long_rest", "not_allowed", values=(restore_only,),
                           allowed=(LONG_REST_ONLY,))
    new = replace(ch, bp_current=ch.bp_current - n)
    if restore_only == LONG_REST_ONLY:
        new = replace(new, bp_long_rest_only=new.bp_long_rest_only + n)
    return commit(new, "spend_bp", "BP -%d" % n)


LONG_REST_ONLY = "long_rest"
REST_ENDS = (ef.SHORT_REST, ef.LONG_REST)      # the long rest ends the "until a short rest" statuses too (Q502, package 74)


@command
def short_rest(ch, spends=(), other_heal=0, extra_bp=0, keep_overcap=False):
    """Short rest: free gains, then spends [(option, {params}), ...], then 'Apply'.
    BP above max is lost at the end unless keep_overcap=True (package 8 C)."""
    session = rs.start_short_rest(bridge.to_rest(ch), other_heal, int(extra_bp) + stg.value(ch, "short_rest_bp"),
                                  stg.value(ch, "short_rest_heal"))     # effect targets (package 17)
    for opt, params in spends:
        if rs.option_taken(session, opt):      # package 63 (rest.md, Q446 changed): once per rest but the heal
            raise CommandError("short rest option taken twice: %s" % opt, "rest_option_taken", values=(opt,))
        session = rs.spend(session, opt, **dict(params))
    new = switch_off_items(bridge.from_rest(ch, rs.apply_short_rest(session, keep_overcap)), SHORT)
    if ch.bp_long_rest_only:           # package 37: the BP of a long-rest-only cost stay missing until the long rest
        cap = max(ch.bp_current, dv.bp_pool(ch).max - ch.bp_long_rest_only)
        new = replace(new, bp_current=min(new.bp_current, cap))
    # rest.md [OWNER]: after the spends the short rest clears ALL temp HP
    new = replace(new, temp_hp=0, statuses=tuple(replace(s, temp_hp_left=0) for s in new.statuses),
                  creatures=tuple(cl.rested(new, c) for c in new.creatures))      # package 96, queue task 40
    new = replace(new, statuses=ef.end_at(new.statuses, ef.SHORT_REST))     # package 72: "until the short rest"
    new = replace(new, temp_hp_spent=sum(dv.temp_hp_own_max(new)))     # own effect temp HP too (pkg 35)
    new = pools.restore_by(new, pools.SHORT_REST)      # resource pools with restore "short_rest" (package 13 C)
    new = rst.guard(ch, rst.rest_hp(ch, new))           # rest HP switch, then restore blocks (package 14 F, G)
    new = us.recharge(new, us.SHORT_REST)               # usage charges (package 14 B)
    new = us.status_recharge(ch, new, (us.SHORT_REST,))  # statuses follow their source (Q108)
    from wp.commands import mechanics_cmds
    new = mechanics_cmds.after_short_rest(new)         # Ranniag exhaustion: energy +1 (package 47)
    return commit(new, "short_rest", "short rest: %s" % (
        ", ".join(o for o, _ in spends) or "free gains only"))


COMBAT_ACTIVE = "combat_active"


@command
def long_rest(ch):
    """Long rest (rest.md): also overload 0 and balance to max [OWNER confirmed]; all items off.
    Refused during combat (package 16 A5, reason combat_active): the UI asks "end combat?" and then calls
    long_rest_end_combat."""
    if ch.in_combat:
        raise CommandError("a long rest is not possible during combat: end the combat first", COMBAT_ACTIVE)
    return _long_rest(ch)


@command
def long_rest_end_combat(ch):
    """End the combat (exactly like end_combat), then the long rest (package 16 A5)."""
    from wp.commands.gear_cmds import end_combat_state, fight_said
    if not ch.in_combat:
        return _long_rest(ch, "long_rest_end_combat", before=ch)
    now = end_combat_state(ch)
    return _long_rest(now, "long_rest_end_combat", before=ch, said=fight_said(now))


def _long_rest(ch, name="long_rest", before=None, said=None):
    # charges of statuses (rage 2/3) come back through the bridge as ability charges (buffs.md)
    new = switch_off_items(bridge.from_rest(ch, rs.long_rest(bridge.to_rest(ch))), LONG)
    new = replace(new, overload=0, bp_long_rest_only=0)        # package 37: the long rest brings every BP back
    from wp.commands import mechanics_cmds
    new = mechanics_cmds.after_long_rest(new)           # Ranniag: the energy back to full (package 48, Q351)
    new = replace(new, balance_current=max(new.balance_current, dv.balance_max(new)))
    # a long rest includes a short one: "long_rest" and "short_rest" pools (package 14, Q88)
    new = pools.restore_by(pools.restore_by(pools.restore_by(new, pools.LONG_REST_DOWN), pools.LONG_REST), pools.SHORT_REST)
    new = rst.guard(ch, rst.rest_hp(ch, new))           # rest HP switch, then restore blocks (package 14 F, G)
    new = us.recharge(new, us.LONG_REST, us.SHORT_REST)  # usage charges (package 14 B, Q96)
    # status charges follow their SOURCE; a status without a source is not refilled (Q108, package 16 G3)
    new = us.status_recharge(ch, new, (us.LONG_REST, us.SHORT_REST), revert=True)
    new, info = end_round_statuses(ch if before is None else before, new)
    from wp.commands import creature_cmds
    new = creature_cmds.rested(new)                     # package 89A
    ended = info.get("ended", ())
    return commit(new, name, "long rest" + ("; ended: %s" % ", ".join(ended) if ended else ""), dict(info, **(said or {})))


def end_round_statuses(before, ch):
    """Package 63 (owner 2026-12-14, Q444 changed, rest.md "Long rest"): the long rest ends every active status
    counted in rounds (effects.ends_on_long_rest: not the flag keep_on_long_rest; until-ended statuses untouched).
    Their aftermath is applied here (an ended status gives its aftermath, buffs.md "Aftermath"); an aftermath that is
    itself a round status without the flag ends too (its rounds pass within the rest, Q452). The handled ids go to
    info["aftermath_done"] so the dispatch does not apply them twice (before: the character before the command, so
    the statuses the end of combat ended get their aftermath here too). Returns (character, info: {} when none)."""
    from wp.model import aftermath
    gone = [s for s in ch.statuses if ef.ends_on_long_rest(s) or (s.active and s.duration in REST_ENDS)]   # pkg 72, 74
    ids = {s.sid for s in gone}
    mid = replace(ch, statuses=tuple(ef.deactivate(s) if s.sid in ids else s for s in ch.statuses))
    handled = {s.sid for s in aftermath.ended(before, mid)}
    mid, done = aftermath.after_end(before, mid)
    late = [s for s in mid.statuses if ef.ends_on_long_rest(s)]
    late_ids = {s.sid for s in late}
    new = replace(mid, statuses=tuple(ef.deactivate(s) if s.sid in late_ids else s for s in mid.statuses))
    names = [s.name for s in gone] + [s.name for s in late]
    if not names and not done:
        return new, {}
    return new, {"ended": tuple(names), "aftermath_done": tuple(sorted(handled | late_ids)), "aftermath": done}


@command
def add_injury(ch, severity=inj.LIGHT, name="", text=""):
    """Take an injury to remove OT (2 / 5 / 12)."""
    need = inj.SEVERITY.get(severity, (0, None))[0]
    if severity in inj.SEVERITY and ch.trauma < need:    # package 50 (GP68): the reason, not "invalid value"
        raise CommandError("not enough OT", "not_enough_ot", values=(need, ch.trauma))
    trauma, injury = inj.take_injury(ch.trauma, severity, name)
    injuries, counter = ids.with_injury_ids(ch.injuries + (replace(injury, text=str(text)),), ch.injury_counter)
    new = replace(ch, trauma=trauma, injuries=injuries, injury_counter=counter)
    return commit(new, "add_injury", "%s injury, OT %d -> %d" % (severity, ch.trauma, trauma))


@command
def set_injury_text(ch, injury_id="", text=""):
    """The description of an injury (package 101, B9): written when it is taken or later, in the play too."""
    if not any(j.jid == injury_id for j in ch.injuries):
        raise CommandError("no injury with id %r" % (injury_id,), "no_injury_id", values=(injury_id,))
    rows = tuple(replace(j, text=str(text or "")) if j.jid == injury_id else j for j in ch.injuries)
    return commit(replace(ch, injuries=rows), "set_injury_text", "injury %s: %s" % (injury_id, text))


@command
def remove_injury(ch, injury_id=""):
    """Remove an injury by its id (manual, editor level, no resource cost, injuries.md). The id is not
    given again to a later injury (the counter stays)."""
    left = tuple(j for j in ch.injuries if j.jid != injury_id)
    if len(left) == len(ch.injuries):
        raise CommandError("no injury with id %r" % (injury_id,), "no_injury_id", values=(injury_id,))
    gone = next(j for j in ch.injuries if j.jid == injury_id)
    # package 58 (GP21): a permanent injury "cannot be healed normally; narrative removal only": warned, never blocked
    info = {"warnings": ("injury_permanent",)} if gone.permanent else {}
    return commit(replace(ch, injuries=left), "remove_injury", "injury %s removed" % injury_id, info)
