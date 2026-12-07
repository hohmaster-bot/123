"""The rule set of the character (package 47 P2, owner 2026-12-07; RULES/modules.md, ARCH/mechanisms.md "Rule sets").

The catalog kind mechanics holds the rule sets (Classic, Godbound, Ranniag: wp/catalog/data/mechanics.json). Exactly
one is active: Character.mechanics, a snapshot of the taken entry (id, name, effects); the default (new and old
characters) is Classic = every current rule unchanged (no effects). A rule set is DATA: its effects set the declared
rule switches of wp/rules_data/switches.json (target switch:<id>, the note is the value) and any other effect target
(Ranniag base_slots +3). The switches of a rule set are read from the active rule set only (value): never from a
feat or an item, so reading them never walks the other effects (the balance max reads one). NOTHING is converted when
the rule set changes: slots, mana, brands and the lost energy stay stored; the rule set only decides what is shown and
what pays.
"""
from dataclasses import dataclass
from typing import Tuple

from wp.core import magic as mg
from wp.core.effects import Effect
from wp.model import switches

CLASSIC = "classic"
SOURCE = "mechanics:"


@dataclass(frozen=True)
class Mechanics:
    mid: str = CLASSIC                 # the catalog entry id of the active rule set
    name: str = ""                     # its name when taken ("" = Classic by default)
    effects: Tuple[Effect, ...] = ()   # switch:<id> notes and other effects of the entry
    chosen: bool = False               # a rule set was taken once: switching again needs the editor mode


def value(ch, sid):
    """The value of a declared choice switch set by the active rule set (else the switches.json default)."""
    got = [e.note for e in ch.mechanics.effects if e.target == switches.PREFIX + sid and e.note]
    return got[-1] if got else switches.SWITCHES[sid]["default"]


def sources(ch):
    """[(source id, effects)] of the active rule set (derived_view.other_sources)."""
    m = ch.mechanics
    return [(SOURCE + m.mid, m.effects)] if m.effects else []


def slots_forbidden(ch):
    """Godbound: the class spell slots cannot be taken and are not shown (the stored slots are kept)."""
    return value(ch, "slots") == "forbidden"


def caster(ch):
    """The casting rules: a slot caster casts by the mage rules with mana while the rule set says so (Godbound)."""
    from wp.model import classes as klass      # package 51 (Q380): the caster type of the class record
    base = klass.caster(ch)
    if base == mg.SLOTS and value(ch, "slot_casting") == "mana":
        return mg.MAGE
    return base


def any_class_spells(ch):
    return value(ch, "spell_classes") == "any"


def brand_line(ch):
    """Ranniag: the brand is its own editable line; other rule sets show it after the name."""
    return value(ch, "item_brand") == "line"


def item_name(ch, item):
    """'<name> [<brand>]' outside the brand line rule sets (the brand is kept, never lost)."""
    brand = getattr(item, "brand", "")
    if brand and not brand_line(ch):
        return "%s [%s]" % (item.name, brand)
    return item.name


def wear(ch):
    return value(ch, "gear_wear") == "on"


def energy(ch):
    """Ranniag exhaustion: the balance max is the energy (combat hits lower it for good)."""
    return value(ch, "balance_energy") == "on"


def energy_lost(ch):
    return ch.energy_lost if energy(ch) else 0


def view(ch):
    """What the UI shows of the rule set: its id and name, and the switches that change buttons and labels."""
    m = ch.mechanics
    return {"id": m.mid, "name": m.name, "chosen": m.chosen, "energy": energy(ch), "energy_lost": energy_lost(ch),
            "wear": wear(ch), "slots_forbidden": slots_forbidden(ch), "brand_line": brand_line(ch),
            "slot_casting": value(ch, "slot_casting"), "spell_classes": value(ch, "spell_classes")}
