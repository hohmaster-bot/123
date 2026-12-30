"""The rule set commands (package 47 P2, owner 2026-12-07; RULES/modules.md, model/rule_set.py).

catalog_add / catalog_buy of kind mechanics -> taken(ch, entry): the rule set of the character becomes that entry
    (a snapshot: id, name, effects). The same active one again is refused (mechanics_active). Switching after a rule
    set was taken once needs the editor mode (the Session refuses outside it: needs_editor) and the result carries
    the warning rules_change ("pravila izmenjatsja"). NOTHING is converted or deleted: slots, mana, brands and the lost
    energy stay stored.
set_slots(circle, value): take class spell slots of a circle (the slot max of the class table, typed by hand; a new
    circle starts full, a lower max cuts the current). Refused while the rule set forbids slots (Godbound).
end_mission(): Ranniag gear wear: every item ON the character (worn / held / carried, not at the base): a thing with
    charges or a quantity loses mechanics.wear_charges of them (min 0) and NO item HP; every other thing loses
    mechanics.wear_hp item HP (min 0; items without HP are not tracked). Refused outside a rule set with gear wear.
restore_energy(): Ranniag exhaustion: the energy (balance max) back to the max for mechanics.energy_bp_cost BP.
"""
from dataclasses import replace

from wp.catalog import convert
from wp.commands.base import CommandError, command, commit
from wp.core import magic as mg
from wp.core.damage import Pool
from wp.model import derived_view as dv
from wp.model import mission
from wp.model import rule_set as rs
from wp.rules_data import rules as rd

KIND = "mechanics"
TAKES = ("catalog_add", "catalog_buy")
RULES_CHANGE = "rules_change"


def needs_editor(ch, command, params):
    """True when the command switches a rule set that was already chosen (the Session gates it, owner)."""
    if ch is None or command not in TAKES or params.get("kind") != KIND:
        return False
    entry = params.get("entry") or {}
    return ch.mechanics.chosen and entry.get("id") != ch.mechanics.mid


def taken(ch, entry):
    if ch.mechanics.chosen and ch.mechanics.mid == entry["id"]:
        raise CommandError("the rule set %s is already active" % entry["id"], "mechanics_active", values=(entry["id"],))
    effects = tuple(convert.effect(x) for x in entry.get("effects", ()))
    return replace(ch, mechanics=rs.Mechanics(entry["id"], str(entry.get("name", "")), effects, True))


def warned(before, after):
    """{"warnings": ("rules_change",)} when a chosen rule set was switched to another one, else {}."""
    if before.mechanics.chosen and before.mechanics.mid != after.mechanics.mid:
        return {"warnings": (RULES_CHANGE,)}
    return {}


@command
def set_mechanic(ch, target="", on=None, value=None, entry=None):
    """Package 102, B9 [OWNER]: one mechanic of the rule set of the hero switched off or on, or its number ("+3 base slots"). entry = the catalog
    entry of the rule set: what can be switched is what it carries; the hero's own copy changes, no other hero and no catalog."""
    known = {e.target: e for e in (convert.effect(x) for x in dict(entry or {}).get("effects", ()))}
    now = next((e for e in ch.mechanics.effects if e.target == target), None)
    if target not in known and now is None:
        raise CommandError("the rule set has no %r" % (target,), "not_found", values=("mechanics", target))
    rest = tuple(e for e in ch.mechanics.effects if e.target != target)
    mine = now or known[target]
    if value is not None:
        mine = replace(mine, value=int(value))
    keep = now is not None if on is None else bool(on)
    new = replace(ch, mechanics=replace(ch.mechanics, effects=rest + ((mine,) if keep or value is not None else ())))
    return commit(new, "set_mechanic", "%s %s" % (target, "on" if keep else "off"), {"target": target, "on": keep, "value": value})


@command
def set_slots(ch, circle=0, value=0):
    if rs.slots_forbidden(ch):
        raise CommandError("the rule set %s forbids slots" % ch.mechanics.mid, "slots_forbidden",
                           values=(ch.mechanics.name or ch.mechanics.mid,))
    c, n = int(circle), int(value)
    if c not in mg.CIRCLES:
        raise CommandError("circle must be 0..9", "circle_must_0_9")
    if n < 0:
        raise CommandError("slots cannot be negative", "slots_negative")
    old = ch.slots.get(c) or dv.slot_pools(ch).get(c)      # package 93: the typed number wins over a table
    slots = dict(ch.slots)
    slots[c] = Pool(n if old is None else min(old.current, n), n)
    spent = {k: v for k, v in ch.slots_spent.items() if k != c}
    return commit(replace(ch, slots=slots, slots_spent=spent), "set_slots", "circle %d: %d slots" % (c, n), {"circle": c, "max": n})


@command
def end_mission(ch):
    if not rs.wear(ch):
        raise CommandError("the rule set %s has no gear wear" % ch.mechanics.mid, "no_gear_wear",
                           values=(ch.mechanics.name or ch.mechanics.mid,))
    hp, n = int(rd.const("mechanics.wear_hp", ch)), int(rd.const("mechanics.wear_charges", ch))
    new, report = mission.wear(ch, hp, n)        # package 84 B: a chance not to lose HP, rolled thing by thing
    worn = report.pop("worn")
    return commit(new, "end_mission", "gear wear: %d items" % len(worn), dict(report, items=worn))


@command
def restore_energy(ch):
    if not rs.energy(ch):
        raise CommandError("the rule set %s has no energy" % ch.mechanics.mid, "no_energy",
                           values=(ch.mechanics.name or ch.mechanics.mid,))
    if ch.energy_lost <= 0:
        raise CommandError("the energy is at its max", "energy_full")
    cost = int(rd.const("mechanics.energy_bp_cost", ch))
    if ch.bp_current < cost:
        raise CommandError("not enough BP", "not_enough_bp")
    return commit(replace(ch, energy_lost=0, bp_current=ch.bp_current - cost), "restore_energy",
                  "energy +%d for %d BP" % (ch.energy_lost, cost), {"energy": ch.energy_lost, "bp": cost})


def after_short_rest(ch):
    """Ranniag exhaustion: a short rest gives back mechanics.energy_short_rest of the lost energy."""
    if not rs.energy(ch):
        return ch
    return replace(ch, energy_lost=max(0, ch.energy_lost - int(rd.const("mechanics.energy_short_rest", ch))))


def after_long_rest(ch):
    """Ranniag exhaustion (package 48, owner Q351: "Dlinnyj polnost'yu regenit vse"): a long rest restores the
    energy fully (nothing stays lost)."""
    if not rs.energy(ch):
        return ch
    return replace(ch, energy_lost=0)


def after_combat(before, ch):
    """Ranniag exhaustion: the hits of this combat that lowered the balance max stay lost after the combat."""
    if not rs.energy(before):
        return ch
    return replace(ch, energy_lost=ch.energy_lost + before.balance_cap_hits)
