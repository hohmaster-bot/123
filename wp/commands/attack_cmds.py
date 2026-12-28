"""Hands slot and attack records (RULES/gear.md "Doll", weapons.md, combat.md).

Hands: one shared slot for everything that needs hands (weapon, shield, special item);
the item's `hands` (0, 1, 2) add up to at most 2. Attack records: weapon + one
chosen group + grip + stat; up to 2 primary records.
"""
from dataclasses import replace

from wp.catalog.weapons_catalog import CONTACT, UNARMED_COMBAT
from wp.commands import shield_drop, status_cmds
from wp.commands.action_cmds import pay_press
from wp.commands.base import CommandError, command, commit
from wp.commands.item_cmds import check_wearable
from wp.core import effects as ef
from wp.core.effects import Effect, Status
from wp.model import counted
from wp.model import press
from wp.model import standard as std
from wp.model import attack_view as av
from wp.model import derived_view as dv
from wp.model import hands as hd
from wp.model import ids
from wp.model import items as itm
from wp.model import iterative as itv
from wp.model import mastery as mst
from wp.model import movement
from wp.model import touch_first
from wp.model import natural
from wp.model import records as rec
from wp.model import weapon_props
from wp.model.character import AttackRecord
from wp.rules_data import rules as rd

# rule numbers that were inline literals (package 20: data, wp/rules_data/constants.json)
TWO_HANDED = rd.ref("hands.two_handed")   # an item needing this many hands is two-handed

MAX_HANDS = rd.ref("hands.max")
GRIPS = ("one", "off", "two")
UNARMED_GROUPS = (UNARMED_COMBAT, CONTACT)


def _set_item(ch, iid, **changes):
    ch.item(iid)
    return replace(ch, items=tuple(replace(it, **changes) if it.iid == iid else it for it in ch.items))


def _check_side(side):
    if side not in ("",) + hd.SIDES:
        raise CommandError("hand must be left or right", "bad_hand_side", values=(side,))


@command
def equip_hands(ch, iid="", side=""):
    """Put an item into the hands slot; the hands of all held items add up to at most 2 (package 24 A1: side = left |
    right; "" = the default: a shield the default shield side, another item the first free hand; two-handed = both)."""
    _check_side(side)
    it = ch.item(iid)
    if itm.in_hand(it):
        raise CommandError("%s is already in the hands" % it.name, "already_hands", values=(it.name,))
    check_wearable(ch, it)             # a shield at HP 0 cannot be taken up; a weapon at HP 0 can
    if it.hands <= 0 and not itm.beside(it):
        raise CommandError("%s needs no hands" % it.name, "needs_no_hands", values=(it.name,))
    if dv.hands_used(_set_item(ch, iid, in_hands=True)) > MAX_HANDS:       # package 87D: a shield makes a spear one-handed
        raise CommandError("not enough free hands for %s (%d of %d used)" % (it.name, dv.hands_used(ch), int(MAX_HANDS)), "not_enough_free_hands", values=(it.name, dv.hands_used(ch), int(MAX_HANDS)))
    free = hd.free_sides(ch)
    if hd.two_handed(it, _set_item(ch, iid, in_hands=True)):
        side = ""
    elif side and side not in free:
        raise CommandError("the %s hand is taken" % side, "hand_occupied", values=(side,))
    elif not side:
        side = next((s for s in hd.preferred(ch, it) if s in free), "")
    from wp.commands import container_cmds as cc  # package 52: requirements warn, never block
    return commit(_set_item(ch, iid, in_hands=True, hand=side, carried=True, pouch=False), "equip_hands",
                  "%s in hands" % it.name, {"warnings": cc.use_warnings(ch, it)})


@command
def unequip_hands(ch, iid=""):
    it = ch.item(iid)
    if not itm.in_hand(it):
        raise CommandError("%s is not in the hands" % it.name, "not_hands", values=(it.name,))
    return commit(_set_item(ch, iid, in_hands=False, hand=""), "unequip_hands", "%s out of hands" % it.name)


@command
def move_hand_item(ch, iid="", side="", swap=False):
    """Move a held item to the other hand (package 24 A1). The target hand taken: refused, or with swap=True the two
    items change hands. A two-handed item holds both hands and cannot move."""
    _check_side(side)
    if not side:
        raise CommandError("hand must be left or right", "bad_hand_side", values=(side,))
    it = ch.item(iid)
    if not itm.in_hand(it):
        raise CommandError("%s is not in the hands" % it.name, "not_hands", values=(it.name,))
    if hd.two_handed(it, ch):
        raise CommandError("%s holds both hands" % it.name, "two_handed_both_hands", values=(it.name,))
    now = hd.side_of(ch, iid)
    if now == side:
        raise CommandError("%s is already in the %s hand" % (it.name, side), "already_in_hand", values=(it.name, side))
    other = hd.occupant(ch, side)
    if other is not None and hd.two_handed(other, ch):
        raise CommandError("the %s hand is taken" % side, "hand_occupied", values=(side,))
    if other is not None and not swap:
        raise CommandError("the %s hand is taken" % side, "hand_occupied", values=(side,))
    new = _set_item(ch, iid, hand=side)
    if other is not None:
        new = _set_item(new, other.iid, hand=now)
    return commit(new, "move_hand_item", "%s to the %s hand" % (it.name, side))


@command
def set_main_hand(ch, rid="", side=""):
    """The main hand of an attack record (package 24 A3): left | right; "" = the default (hands.main_default)."""
    _check_side(side)
    if not any(r.rid == rid for r in ch.attacks):
        raise CommandError("no attack record %r" % (rid,), "no_attack_record", values=(rid,))
    attacks = tuple(replace(r, main_hand=side) if r.rid == rid else r for r in ch.attacks)
    return commit(replace(ch, attacks=attacks), "set_main_hand", "%s main hand %s" % (rid, side or "default"))


@command
def add_attack(ch, iid="", group="", grip="one", stat="", rid=""):
    """New attack record. Weapon: the group must be one of the weapon's groups.
    Unarmed: Unarmed combat (or Contact). Every record is a main attack record (package 12 B);
    maneuvers live in the character's maneuver list (maneuver_cmds)."""
    if grip not in GRIPS:
        raise CommandError("grip must be one, off or two", "grip_must_one_off")
    if rec.is_unarmed(ch, iid):
        if group not in UNARMED_GROUPS:
            raise CommandError("unarmed attacks use Unarmed combat or Contact", "unarmed_attacks_use_unarmed")
        card = next((i for i in ch.items if i.iid == iid), None)
        if card is not None and card.finesse and grip == "two":
            raise CommandError("a finesse weapon is held in one hand or the off-hand only (owner)", "finesse_weapon_held_one")
    else:
        it = ch.item(iid)
        groups = mst.ways(ch, it) if it.groups else rec.attack_groups(it, ch)     # a shield without groups: Contact
        if not groups:
            raise CommandError("%s is not a weapon" % it.name, "not_weapon", values=(it.name,))
        group = group or groups[0]
        if group not in groups:
            raise CommandError("%s is not in group %r" % (it.name, group), "not_group", values=(it.name, group))
        if it.hands == TWO_HANDED and grip != "two":
            raise CommandError("%s is two-handed" % it.name, "two_handed", values=(it.name,))
        if grip == "off" and it.hands == TWO_HANDED:
            raise CommandError("a two-handed weapon cannot be off-hand", "two_handed_weapon_cannot")
        if grip == "two" and it.finesse:
            raise CommandError("a finesse weapon is held in one hand or the off-hand only (owner)", "finesse_weapon_held_one")
    if not rid:                        # made by the program (D7); a number is added on a collision
        rid = ids.unique("%s:%s:%s" % (iid, group, grip), (r.rid for r in ch.attacks))
    if any(r.rid == rid for r in ch.attacks):
        raise CommandError("attack record already exists: %s" % rid, "attack_record_already_exists", values=(rid,))
    record = AttackRecord(rid=rid, item=iid, group=group, grip=grip, stat=stat)
    return commit(replace(ch, attacks=ch.attacks + (record,)), "add_attack", "attack %s" % rid)


@command
def remove_attack(ch, rid=""):
    left = tuple(r for r in ch.attacks if r.rid != rid)
    if len(left) == len(ch.attacks):
        raise CommandError("no attack record %r" % (rid,), "no_attack_record", values=(rid,))
    return commit(replace(ch, attacks=left), "remove_attack", "attack %s removed" % rid)


@command
def set_twf(ch, rid="", off="", on=True):
    """Two-weapon combination on a record (it begins). off = the record of the other weapon, "" = the one in the other
    hand or the other end of a double weapon. Allowed only with two weapons in the hands or a double weapon."""
    from wp.model import twf
    new = twf.toggled(ch, rid, on, off or None)
    rec_ = next((r for r in new.attacks if r.rid == rid), None)
    if rec_ is None:
        raise CommandError("no attack record %r" % (rid,), "no_attack_record", values=(rid,))
    if on:
        if not twf.available(new, rec_, rec_.twf_off):
            raise CommandError("two-weapon combination needs two weapons in the hands or a double weapon", "two_weapon_combination_needs")
        if rec_.twf_off:
            other = next((r for r in new.attacks if r.rid == rec_.twf_off), None)
            if other is None or other.item == rec_.item:
                raise CommandError("the off-hand record must be another weapon", "off_hand_record_must")
        elif rec_.item == rec.UNARMED or not weapon_props.card(new, new.item(rec_.item), rec_.group).double:
            raise CommandError("without an off-hand record the weapon must be a double weapon", "without_off_hand_record")
    return commit(new, "set_twf", "%s two-weapon %s" % (rid, "on" if on else "off"))


@command
def set_primary_attack(ch, rid="", on=True):
    """Mark a record primary (at most 2) or not."""
    if not any(r.rid == rid for r in ch.attacks):
        raise CommandError("no attack record %r" % (rid,), "no_attack_record", values=(rid,))
    if on and sum(1 for r in ch.attacks if r.primary and r.rid != rid) >= rec.MAX_PRIMARY:
        raise CommandError("at most %d primary attack records" % rec.MAX_PRIMARY, "most_primary_attack_records", values=(rec.MAX_PRIMARY,))
    attacks = tuple(replace(r, primary=bool(on)) if r.rid == rid else r for r in ch.attacks)
    return commit(replace(ch, attacks=attacks), "set_primary_attack",
                  "%s primary %s" % (rid, "on" if on else "off"))


AGGRESSIVE_SOURCE = "way:aggressive"


def _aggressive(ch, name):
    """Package 83 E1: the status of the aggressive attack; used again it is renewed, never doubled."""
    effect = Effect("ac", int(rd.const("way.aggressive.ac", ch)))
    rounds = int(rd.const("way.aggressive.rounds", ch))
    have = next((s for s in ch.statuses if s.source == AGGRESSIVE_SOURCE), None)
    if have is None:
        st = Status(name, source=AGGRESSIVE_SOURCE, effects=(effect,), duration=ef.TICKS, full_ticks=rounds)
        return status_cmds._put_on(ch, st, rounds)[0]
    again = replace(have, active=True, remaining=rounds, full_ticks=rounds, effects=(effect,))
    return replace(ch, statuses=tuple(again if s.sid == have.sid else s for s in ch.statuses))


def _one_or_two(ch, record, way):
    """The character as this press sees the record: "double" = with both weapons, "one" = with this one alone (package 87B)."""
    from wp.model import twf
    if way == std.DOUBLE and not twf.offered(ch, record):
        raise CommandError("two-weapon combination needs two weapons in the hands or a double weapon", "two_weapon_combination_needs")
    return twf.toggled(ch, record.rid, way == std.DOUBLE) if way in std.HANDS else ch


def _device(ch, rid, times, balance):
    """The attack of a device (package 89B, the extra arms): outside the row of attacks, so many times a round, its price in
    balance; more often or short of balance = a warning, never a refusal."""
    info = {"iterative": 0, "device": 1}
    if ch.in_combat:
        n = movement.uses(ch, rid)
        if n >= times:
            info["warnings"] = (("device_again", natural.name(ch, rid), times),)
        ch = movement.used(ch, rid)
        if balance:
            have = ch.balance_current
            info["balance"] = balance
            if have < balance:
                info["warnings"] = tuple(info.get("warnings", ())) + (("device_balance", balance, have),)
            ch = replace(ch, balance_current=max(0, have - balance))
    return commit(ch, "use_attack", "attack %s by a device" % rid, info)


def _shooting(ch, rid):
    """The things this press attacks with: the weapon, and the second one of a double attack."""
    r = next((x for x in rec.records(ch) + rec.visible(ch) if x.rid == rid), None)
    off = next((x for x in ch.attacks if r is not None and r.twf and x.rid == r.twf_off), None)
    return {x.item for x in (r, off) if x is not None}


@command
def use_attack(ch, rid="", way="", label="", sids=()):
    """way (package 83 E): "" / "aimed" / "aggressive"; the aggressive one puts its AC status, named label;
    sids = the switches of the damage thrown at once;
    "double" / "one" (package 87B) = both weapons / this one alone, whatever the toggle of the record says.
    The "attack" button (package 16 C): one use of an attack record. The iterative counter +1; the view shows the
    penalty of the NEXT attack. Refused for an unknown or unavailable record. Package 39 P4 (audit): the default
    unarmed record (always shown, not stored) counts too."""
    record = next((r for r in rec.records(ch) + rec.visible(ch) if r.rid == rid), None)
    if record is None:
        raise CommandError("no attack record %r" % (rid,), "no_attack_record", values=(rid,))
    if way not in ("",) + std.WAYS + std.HANDS:
        raise CommandError("unknown way of an attack %r" % (way,), "no_attack_record", values=(way,))
    held = _one_or_two(ch, record, way)
    ok, why = rec.attack_available(held, next((r for r in held.attacks if r.rid == rid), record))
    if not ok:
        raise CommandError("attack %s is not available: take %s in hand" % (rid, ", ".join(why["missing"]) or "?"),
                           "attack_not_available", values=(rid,), missing=tuple(why["missing"]))
    times, balance = natural.limit_of(ch, rid) if natural.is_ref(rid) else (0, 0)
    if times:
        return _device(ch, rid, times, balance)
    pen = itv.penalty(ch, record)
    holds = ch.in_combat and counted.holds_series(ch, record.group)   # package 84: the series stands still
    step = 0 if holds else 1
    if record.cost_reactions:          # an attack of opportunity / readied attack record (package 22 A2)
        from wp.commands import reaction_cmds
        ch = reaction_cmds.spend(ch, record.cost_reactions)
    ch, info = pay_press(ch, press.of(record, press.attack(ch)),           # package 83 B
                         {"iterative": pen, "count": ch.iterative_count + step})
    if ch.in_combat:                   # package 83 D5: a status "after N attacks"
        ch = counted.after_attack(ch, record.group)
        if way == std.AGGRESSIVE:      # its own status is put after the count: not itself
            ch = _aggressive(ch, label or way)
        ch = shield_drop.after(ch, record)
        ch = movement.attacked(weapon_props.shot(ch, _shooting(held, rid)))
        ch = touch_first.struck(ch, record)            # package 94B
    if sids:                           # package 87B: the damage is thrown by the same press, its switches are paid by it
        from wp.commands import strike_cmds
        ch = strike_cmds.take(ch, sids, info)
    return commit(replace(ch, iterative_count=ch.iterative_count + step), "use_attack",
                  "attack %s, iterative %d" % (rid, pen), info)


@command
def free_attack(ch, rid=""):
    """A free attack (package 79b F, the owner: chosen on a reaction, no iterative penalty): one reaction is spent, the
    series does not count it. Refused: unknown, not available, not qualified (weapons.md "no free attacks"), no
    reaction left."""
    record = next((x for x in rec.records(ch) + rec.visible(ch) if x.rid == rid), None)
    if record is None:
        raise CommandError("no attack record %r" % (rid,), "no_attack_record", values=(rid,))
    ok, why = rec.attack_available(ch, record)
    if not ok:
        raise CommandError("attack %s is not available: take %s in hand" % (rid, ", ".join(why["missing"]) or "?"),
                           "attack_not_available", values=(rid,), missing=tuple(why["missing"]))
    item = next((x for x in ch.items if x.iid == record.item), None)
    if av.qualification(ch, record, item):
        raise CommandError("not qualified with the weapon of %s: no free attacks" % rid, "free_attack_unqualified",
                           values=(rid,))
    from wp.commands import reaction_cmds
    new = shield_drop.after(reaction_cmds.spend(ch, 1), record)
    new = counted.after_attack(new, record.group, free=True) if ch.in_combat else new      # package 95R: "the next attack roll"
    new = movement.attacked(weapon_props.shot(new, {record.item})) if ch.in_combat else new
    return commit(new, "free_attack", "free attack %s" % rid, {"left": reaction_cmds.reactions_current(new)})


@command
def set_iterative_count(ch, n=0):
    """Set the current iterative series by hand (package 16 C)."""
    n = int(n)
    if n < 0:
        raise CommandError("the iterative count cannot be negative", "iterative_count_negative", values=(n,))
    return commit(replace(ch, iterative_count=n), "set_iterative_count", "iterative count %d" % n)
