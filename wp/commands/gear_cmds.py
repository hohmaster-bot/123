"""Item activation, combat start/end, end of cycle (gear.md, resources.md, buffs.md, narrative.md)."""
from dataclasses import replace

from wp.commands import pool_cmds
from wp.commands.base import CommandError, Result, command, commit
from wp.core import effects as ef
from wp.i18n import numbers as num
from wp.model import asleep
from wp.model import attention
from wp.model import counted
from wp.model import derived_view as dv
from wp.model import grades
from wp.model import movement
from wp.model import weapon_props
from wp.model import restores as rst
from wp.model import usage as us
from wp.model import items as itm
from wp.model.character import LogEntry
from wp.rules_data import rules as rd

SHORT = "short"
LONG = "long"
DAY = "day"                # until the end of the SHORT rest
DECADE = "decade"          # until the end of the LONG rest
UNTIL = {DAY: SHORT, DECADE: LONG}
NOT_SET = "activation price not set"
NO_HARDNESS = "item has no hardness: use damage_item"


def _put(ch, item):
    return replace(ch, items=tuple(item if it.iid == item.iid else it for it in ch.items))


@command
def damage_item(ch, iid="", amount=0):
    """Damage to an item's HP (gear.md, package 6). Below 0 -> destroyed for good."""
    it = ch.item(iid)
    if it.destroyed:
        raise CommandError("destroyed: %s" % it.name, "item_destroyed", values=(it.name,))
    if amount < 0:
        raise CommandError("damage cannot be negative", "damage_cannot_negative")
    p = dv.picks(ch, it)
    new = itm.damaged(it, amount, p)
    return commit(_put(ch, new), "damage_item", "%s -%d HP -> %d (%s)" % (
        it.name, amount, new.hp_current, itm.state(new, p)))


@command
def hit_item(ch, iid="", damage=0, parry=False):
    """An attack on an item (package 9 G): notches = floor(damage / final hardness), 1 notch = 1 item HP;
    a durable item (armor, shield) loses at most 1. Hardness 0: no automatic notches, nothing changes
    (soft refusal: use damage_item)."""
    it = ch.item(iid)
    if it.destroyed:
        raise CommandError("destroyed: %s" % it.name, "item_destroyed", values=(it.name,))
    if damage < 0:
        raise CommandError("damage cannot be negative", "damage_cannot_negative")
    p = dv.picks(ch, it)
    n = itm.notches(it, damage, p, it.parry_hardness if parry else 0)      # package 93: a sword that is strong in a parry
    if n is None:
        return Result(state=ch, entry=LogEntry(command="hit_item"), events=(),
                      info={"refused": NO_HARDNESS})
    if n == 0:                         # no notch: nothing changes (review 5 F16 / F18: not a hidden write of full HP)
        return commit(ch, "hit_item", "%s hit %d -> no notch" % (it.name, damage), {"notches": 0})
    new = itm.damaged(it, n, p)
    return commit(_put(ch, new), "hit_item", "%s hit %d -> %d notch(es), HP %d (%s)" % (
        it.name, damage, n, new.hp_current, itm.state(new, p)), {"notches": n})


@command
def set_item_hp(ch, iid="", value=0):
    """Manual item HP (edit mode). A destroyed item cannot be healed; below 0 -> destroyed."""
    it = ch.item(iid)
    if it.destroyed:
        raise CommandError("destroyed: %s" % it.name, "item_destroyed", values=(it.name,))
    new = itm.with_hp(it, value)
    return commit(_put(ch, new), "set_item_hp", "%s HP = %d (%s)" % (
        it.name, new.hp_current, itm.state(new, dv.picks(ch, it))))

ACTIVATION_LEAST = rd.ref("gear.activation_spirit_least")


def _prices(item):
    return {k: v for k, v in ((DAY, item.activation_day), (DECADE, item.activation_decade)) if v > 0}


def activation_spirit(ch, item, kind):
    """The spirit an activation costs this character (package 87C): nothing for the loved thing and for a consumable of who
    may, else the price of the card with what lowers it, never below 1."""
    from wp.model import sheet_targets as stg
    price = _prices(item)[kind]
    if grades.free_item(ch, item.iid) or item.consumable and stg.value(ch, "activation_consumable_free") > 0:
        return 0
    return max(min(price, ACTIVATION_LEAST), price + stg.value(ch, "activation_spirit"))


@command
def activate_item(ch, iid="", kind=None):
    """Activate an item for spirit: "day" (until the short rest) or "decade" (until the long
    rest), each with its own price on the card (gear.md [OWNER]). No price set -> soft refusal
    (the sheet does not change). One price set -> that one works."""
    it = ch.item(iid)
    if it.destroyed:
        raise CommandError("destroyed: %s" % it.name, "item_destroyed", values=(it.name,))
    if it.activated:
        raise CommandError("already activated: %s" % it.name, "already_activated", values=(it.name,))
    prices = _prices(it)
    if kind is None and len(prices) == 1:
        kind = next(iter(prices))
    if kind is not None and kind not in prices:
        prices = {}
    if not prices:
        return Result(state=ch, entry=LogEntry(command="activate_item"), events=(),
                      info={"refused": NOT_SET})
    if kind is None:
        raise CommandError("%s: choose day or decade" % it.name, "choose_day_decade", values=(it.name,))
    spirit = activation_spirit(ch, it, kind)
    if ch.spirit_current < spirit:
        raise CommandError("not enough spirit: need %d, have %d" % (spirit, ch.spirit_current), "not_enough_spirit_need", values=(spirit, ch.spirit_current))
    on = replace(itm.switch(it, True, dv.picks(ch, it)), active_until=UNTIL[kind])        # enchanted: current HP +N
    new = replace(_put(ch, on), spirit_current=ch.spirit_current - spirit)
    from wp.commands import container_cmds as cc  # package 52: requirements warn, never block
    return commit(new, "activate_item", "%s activated for %d spirit (%s)" % (it.name, spirit, kind),
                  {"warnings": cc.use_warnings(ch, it)})


@command
def deactivate_item(ch, iid=""):
    it = ch.item(iid)
    if not it.activated:
        raise CommandError("not activated: %s" % it.name, "not_activated", values=(it.name,))
    return commit(_put(ch, itm.switch(it, False, dv.picks(ch, it))), "deactivate_item", "%s deactivated" % it.name)


def switch_off_items(ch, rest_kind):
    """Short rest switches off "day" items; long rest switches off all."""
    items = tuple(itm.switch(it, False, dv.picks(ch, it))
                  if it.activated and (rest_kind == LONG or it.active_until == SHORT) else it
                  for it in ch.items)
    return replace(ch, items=items)


@command
def start_combat(ch):
    if ch.in_combat:
        raise CommandError("combat already active", "combat_already_active")
    cap = dv.balance_max_base(ch)          # snapshot of the balance cap (package 9 C)
    ch = rst.guard(ch, pool_cmds.start_numbers(pool_cmds.restore_by(ch, pool_cmds.COMBAT_START)))   # "combat_start" pools; restore blocks
    ch = us.status_recharge(ch, us.recharge(ch, us.COMBAT_START), (us.COMBAT_START,))   # usage charges, statuses (Q108)
    ch = weapon_props.all_loaded(movement.clear(ch))
    return commit(replace(ch, in_combat=True, balance_cap_hits=0, balance_cap_start=cap, combat_round=1,
                          combat_morale_peak=0, combat_ot_start=ch.trauma, combat_ot_gained=0, fight_morale=None, fight_ot=None), "start_combat",
                  "combat started, balance cap %d" % cap)


@command
def end_combat(ch):
    """End of combat: temp HP are NOT touched (button temp HP live to the short rest, buff temp HP
    live with the buff; resources.md [OWNER]),
    'until end of combat' statuses removed with their temp HP (buffs.md), overload reset to 0
    (resources.md [OWNER]), morale scale reset to 0 (defense.md [OWNER])."""
    if not ch.in_combat:
        raise CommandError("no combat is active", "no_combat_active")
    new = end_combat_state(ch)
    return commit(new, "end_combat", "combat ended", fight_said(new))


def fight_said(ch):
    """What the journal line of the end says (package 93 4.3); {} = the start of the combat is not known."""
    return {} if ch.fight_ot is None else {"morale": num.signed(ch.fight_morale), "ot": ch.fight_ot}


def end_combat_state(ch):
    """The state after the end of combat (end_combat, long_rest_end_combat). Iterative series cleared (package 16 C).
    Package 38: the largest |morale| stays stored and its comfort is offered as a reminder with a button."""
    from wp.model import body_view as bv
    from wp.model import fight_comfort as fc
    known = ch.combat_ot_start is not None
    ch = fc.offer(replace(ch, combat_morale_peak=fc.peak(ch), fight_morale=bv.morale_bonus(ch) if known else None,
                          fight_ot=fc.ot_gained(ch) if known else None, combat_ot_start=None, combat_ot_gained=0))
    new = replace(weapon_props.all_loaded(movement.clear(ch)), in_combat=False, combat_round=0, overload=0, morale_scale=0, balance_cap_hits=0, balance_cap_start=None,
                  statuses=counted.end_combat(ef.end_combat(ch.statuses)), iterative_count=0, reactions_current=None,
                  actions_current=None, casting={})
    from wp.commands import creature_cmds, mechanics_cmds
    new = asleep.combat_over(creature_cmds.combat_over(new))        # package 89A; package 87C: the counters of a combat
    new = mechanics_cmds.after_combat(ch, new)      # Ranniag exhaustion: the lost max stays lost (package 47)
    return us.status_recharge(new, us.recharge(new, us.COMBAT_END), (us.COMBAT_END,))   # "combat_end" (package 17)


@command
def end_cycle(ch):
    """End of cycle (narrative.md [OWNER]): adds Attention (1 + levels 3, 6, 9... + drives 4+)
    and burns unspent OV, drops BP above max; charges "cycle_end" go back to max (package 70 B). Nothing else: it does
    not run a long rest (separate button)."""
    gain = dv.attention_per_cycle(ch)
    bp = min(ch.bp_current, dv.bp_max(ch))          # BP above max is dropped (package 8 C)
    new = replace(ch, attention=ch.attention + gain, ov=0, ov_craft=0, bp_current=bp)
    new = us.status_recharge(new, us.recharge(new, us.CYCLE_END), (us.CYCLE_END,))
    new, said = _each_cycle(new)
    new = replace(new, injuries=tuple(replace(j, ignored=False) if j.ignored else j for j in new.injuries))
    return commit(new, "end_cycle",
                  "attention +%d, OV %d burned" % (gain, ch.ov), {"gain": gain, "burned": ch.ov,
                                                                  "reminders": tuple(_open_quests(ch)) + said})


def _each_cycle(ch):
    """Package 87C: what an ability wants once a cycle (Feat.each_cycle): done = only its mark goes, not done = its status
    comes by itself and is said. -> (character, reminders)."""
    said = []
    for f in ch.feats:
        if not f.each_cycle:
            continue
        mark, sid = f.each_cycle
        if any(s.sid == mark and s.active for s in ch.statuses):
            ch = replace(ch, statuses=tuple(ef.deactivate(s) if s.sid == mark else s for s in ch.statuses))
        elif any(s.sid == sid and not s.active for s in ch.statuses):
            from wp.commands.base import REGISTRY
            ch = REGISTRY["activate_status"](ch, sid=sid).state
            said.append(("reminder.cycle_missed", tuple(next((s.name for s in ch.statuses if s.sid == x), f.title) for x in (sid, mark))))
    return ch, tuple(said)


def _open_quests(ch):
    """Package 28 B7: "open quest of drive X, penalty: <text>" for every drive at the quest level with a taken quest."""
    from wp.commands import drive_cmds
    return drive_cmds.open_quests(ch)


OV_MIN = rd.ref("attention.ov_min")
QUESTS_MIN = rd.ref("attention.quests_min")


@command
def convert_attention(ch, n=1, craft=False):
    """n Attention, each -> max(2, Con mod) + attention course OV (training.md attention course, option 3). craft:
    twice as many, kept apart - only for craft, drives and lenses; they burn with the OV (package 86 T)."""
    if ch.attention < 1:
        raise CommandError("no attention", "no_attention")
    n = int(n)
    if not 1 <= n <= ch.attention:
        raise CommandError("not enough attention: have %d, spend %d" % (ch.attention, n), "not_enough_attention_have",
                           values=(ch.attention, n))
    gain = n * (max(OV_MIN, dv.ability_mod(ch, "con")) + attention.course(ch, "ov"))
    if craft:
        gain += gain                               # "twice that, only on professions, drives or lenses"
        new = replace(ch, attention=ch.attention - n, ov_craft=ch.ov_craft + gain)
    else:
        new = replace(ch, attention=ch.attention - n, ov=ch.ov + gain)
    return commit(new, "convert_attention", "attention -%d, OV +%d" % (n, gain), {"gain": gain})


@command
def attention_quests(ch, n=1):
    """Attention, narrative option 1 (training.md): per attention max(1, Wis mod) + attention course quests from courts
    until the next long rest. Only the attention is spent; the journal keeps the line."""
    n = int(n)
    if not 1 <= n <= ch.attention:
        raise CommandError("not enough attention: have %d, spend %d" % (ch.attention, n), "not_enough_attention_have",
                           values=(ch.attention, n))
    quests = n * (max(QUESTS_MIN, dv.ability_mod(ch, "wis")) + attention.course(ch, "quests"))
    return commit(replace(ch, attention=ch.attention - n), "attention_quests",
                  "attention -%d, court quests %d" % (n, quests), {"quests": quests, "n": n})


@command
def spend_ov(ch, n=1, note=""):
    """Spend OV (recipes, narrative); note (package 101, B7) = for what: words of the journal."""
    n = int(n)
    if n < 0 or n > ch.ov:
        raise CommandError("not enough OV: need %d, have %d" % (n, ch.ov), "not_enough_ov_need", values=(n, ch.ov))
    return commit(replace(ch, ov=ch.ov - n), "spend_ov", "OV -%d%s" % (n, " (%s)" % note if note else ""))


@command
def burn_ov(ch):
    """Burn all unspent OV by hand."""
    return commit(replace(ch, ov=0), "burn_ov", "OV %d burned" % ch.ov)
