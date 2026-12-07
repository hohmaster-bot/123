"""Class system v0 (package 25 B; RULES/progression.md "Class system v0"). One class, no multiclass.

Without a class (class_id "") everything is as before: Character.bab, save_base, hit_die, divine_slots typed by hand.
With a class (Character.class_info, a snapshot of the catalog entry):
- BAB = level * class.bab_factor[growth], rounded down; Character.bab_override wins when set.
- base save = good: class.save_good_base + level // class.save_good_divisor; poor: level // class.save_poor_divisor;
  Character.save_override[save] wins when set (ASSUMPTION formulas, Q167).
- hit die = the class die (level_up cap and level 1 HP); 0 in the class = Character.hit_die.
- spellbook: the default discount of learn_spell; divine / spell_failure_mode: the failure mode default.
- professionalism: a class with its own professionalism refuses the 300 option; picks must be class skills.
Package 45 (RULES/classes.md D-C1): a class of the owner catalog has typed_numbers: BAB and saves stay the values the
player types, the class gives the hit die, class skills, spellbook and professionalism.
Package 51 (owner Q380: "Mana - eto istochnik iz klassa. Kak i BBA, kak i bazovye spasbroski (ot klassa + modifikatory
statov + ostal'noe)"): the typed numbers live in the CLASS RECORD (ClassInfo bab / fort / ref / will, caster, mana;
command set_class_numbers): a typed_numbers class gives BAB = class bab + Character.bab and base save = class save +
Character.save_base (the stored sheet numbers stay a base, 0 for a new character, no sheet form edits them); any class
gives its mana (added to the mana max) and its caster type (else Character.caster).
"""
import math

from wp.model.class_types import GOOD, POOR
from wp.rules_data import rules as rd


def info(ch):
    return ch.class_info if ch.class_id and ch.class_info is not None else None


def class_bab(ci, level, ch=None):
    factor = rd.const("class.bab_factor", ch).get(ci.bab_growth, 0)
    return int(math.floor(level * float(factor)))


def class_save(ci, key, level, ch=None):
    if ci.saves.get(key, POOR) == GOOD:
        return int(rd.const("class.save_good_base", ch)) + level // int(rd.const("class.save_good_divisor", ch))
    return level // int(rd.const("class.save_poor_divisor", ch))


def bab(ch):
    ci = info(ch)
    if ci is None:
        return ch.bab
    if ci.typed_numbers:
        return ch.bab + int(ci.bab)
    return ch.bab_override if ch.bab_override is not None else class_bab(ci, ch.level, ch)


def save_base(ch, key):
    ci = info(ch)
    if ci is None:
        return int(ch.save_base.get(key, 0))
    if ci.typed_numbers:
        return int(ch.save_base.get(key, 0)) + int(getattr(ci, key, 0))
    if key in ch.save_override:
        return int(ch.save_override[key])
    return class_save(ci, key, ch.level, ch)


def class_part(ch, number):
    """The part of a number the class record gives (Sources: the class row), 0 without a class: "bab", "fort", "ref",
    "will" (a typed_numbers class), "mana" (any class)."""
    ci = info(ch)
    if ci is None or (number != "mana" and not ci.typed_numbers):
        return 0
    return int(getattr(ci, number, 0))


def mana(ch):
    """The class mana (package 51, Q380), 0 without a class."""
    return class_part(ch, "mana")


def caster(ch):
    """The caster type: the class record's when it names one, else Character.caster (package 51, Q380)."""
    ci = info(ch)
    return ci.caster if ci is not None and ci.caster else ch.caster


def mana_enabled(ch):
    """Mana counts (short rest option, the resources): the sheet flag, or a mana caster / class mana (package 51)."""
    from wp.core import magic as mg
    return bool(ch.mana_enabled or caster(ch) == mg.MAGE or mana(ch) > 0)


def hit_die(ch):
    ci = info(ch)
    return ci.hit_die if ci is not None and ci.hit_die > 0 else ch.hit_die


def divine(ch):
    ci = info(ch)
    return ci.divine if ci is not None else ch.divine_slots


def failure_mode_default(ch):
    """"" = decide by the divine flag (spell_view)."""
    ci = info(ch)
    return ci.spell_failure_mode if ci is not None else ""


def spellbook(ch):
    ci = info(ch)
    return bool(ci.spellbook) if ci is not None else False


def own_professionalism(ch):
    ci = info(ch)
    return bool(ci.own_professionalism) if ci is not None else False


def spells_known_limit(ch, circle):
    """Package 45 (Koldun, owner text: over the limit of known spells learning costs double): the known spells of
    the circle at the character level from the class table, or None (no table, no row)."""
    ci = info(ch)
    row = ci.spells_known.get(str(ch.level)) if ci is not None else None
    if not row or not 0 <= int(circle) < len(row):
        return None
    return int(row[int(circle)])


