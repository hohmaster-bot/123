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


def caster_level(ch):
    """Package 88: the level the spells are cast at: the level of the hero, less what the class says."""
    ci = info(ch)
    return max(1, int(ch.level) - ci.caster_less) if ci is not None and ci.caster_less else int(ch.level)


def class_part(ch, number):
    """The part of a number the class record gives (Sources: the class row), 0 without a class: "bab", "fort", "ref",
    "will" (a typed_numbers class), "mana" (any class)."""
    ci = info(ch)
    if ci is None or (number != "mana" and not ci.typed_numbers):
        return 0
    if number == "mana":
        return mana(ch)
    return int(getattr(ci, number, 0))


TABLE = "table"
MANUAL = "manual"
PROGRESSION = "progression"            # package 55 (owner, Q393): the mana table of a class the player chose
NONE = "none"                          # package 55: no class mana
MANA_MODES = (TABLE, MANUAL, PROGRESSION, NONE)
OWN = "own"                            # the progression the player types (set_class_magic)


def _row(table, level):
    """The value of a level table (index 0 = level 1; above the table = its last row), None for an empty table."""
    if not table:
        return None
    return int(table[min(max(1, int(level)), len(table)) - 1])


def _magic(ch, name):
    """Package 93: the tables of the first ability on the sheet that carries the table `name` ("slots" / "mana")."""
    return next((f.magic for f in ch.feats if f.magic is not None and getattr(f.magic, name)), None)


def own_mana_table(ch):
    """The mana table of the class itself, else the one an ability on the sheet carries; an ability that carries
    slots too gives its mana only where the rule set casts slots with mana (Godbound)."""
    ci = info(ch)
    if ci is None or ci.mana_table:
        return () if ci is None else tuple(ci.mana_table)
    from wp.model import rule_set
    m = _magic(ch, "mana")
    if m is None or (m.slots and rule_set.value(ch, "slot_casting") != "mana"):
        return ()
    return tuple(m.mana)


def table_slots(ch):
    """{circle: slots a day} of the ability table at the level, with the bonus for a high stat; {} without one."""
    m = _magic(ch, "slots")
    if m is None:
        return {}
    from wp.model import derived_view as dv
    row = m.slots[min(max(1, int(ch.level)), len(m.slots)) - 1]
    mod, step = dv.ability_mod(ch, m.stat), int(rd.const("class.bonus_slot_step", ch))
    return {c: n + ((mod - c) // step + 1 if mod >= c else 0) for c, n in enumerate(row, 1) if n >= 0}


def low_stat(ch, circle=None):
    """(("spell_stat_low.<stat>", needed),) when the stat is below what a spell of the circle needs (circle None:
    the first circle of the table the stat is too low for), else (). A warning, never a block."""
    m = _magic(ch, "slots")
    if m is None:
        return ()
    from wp.model import derived_view as dv
    circles = sorted(table_slots(ch)) if circle is None else [int(circle)] if int(circle) > 0 else []
    have, base = dv.ability_current(ch, m.stat), int(rd.const("class.spell_stat_base", ch))
    need = next((base + c for c in circles if have < base + c), None)
    return () if need is None else (("spell_stat_low." + m.stat, need),)


def _mana_table(ci, mode):
    """Package 55 (owner, Q393 changed): the mana table of the class itself, or of the MANA progression the player
    chose; never the table of the circle progression (the circle progression stays separate from the mana)."""
    return tuple(ci.progression_mana) if mode == PROGRESSION else tuple(ci.mana_table)


def mana_mode(ch):
    """Package 54/55: "table" (the class's own mana table), "progression" (the mana table of a chosen class),
    "manual" (the typed number) or "none". "" (nothing chosen) = the own table when the class has one, else the typed
    mana when one was typed (> 0), else none: a class WITHOUT a mana table has NO class mana by default."""
    ci = info(ch)
    if ci is None:
        return MANUAL
    if ci.mana_mode in MANA_MODES:
        return ci.mana_mode
    if own_mana_table(ch):
        return TABLE
    return MANUAL if int(ci.mana) > 0 else NONE


def mana(ch):
    """The class mana (package 93: a class may wait for an ability that carries its table; package 51, Q380; package 54: by the class level table or typed "vruchnuyu"; package 55: by
    a chosen mana progression, or none), 0 without a class. A table mode without a table gives 0."""
    ci = info(ch)
    if ci is None:
        return 0
    mode = mana_mode(ch)
    if mode == NONE:
        return 0
    if mode in (TABLE, PROGRESSION):
        v = _row(_mana_table(ci, mode) if mode == PROGRESSION else own_mana_table(ch), ch.level)
        return 0 if v is None else v
    return int(ci.mana)


def mana_source(ch):
    """(mode, name) of the class mana for the Sources / the Class tab: the class name, the progression class name."""
    ci = info(ch)
    if ci is None:
        return NONE, ""
    mode = mana_mode(ch)
    if mode == PROGRESSION:
        return mode, ci.mana_progression_name or ci.mana_progression
    return mode, ci.name or ci.cid


def circle_table(ci):
    """The circle table in use: the progression's (another class / own) or the class's own."""
    return tuple(ci.progression_table) if ci.progression else tuple(ci.circle_table)


def max_circle(ch):
    """Package 54: the max spell circle of the level from the chosen progression; None = no class / no table."""
    ci = info(ch)
    return None if ci is None else _row(circle_table(ci), ch.level)


def max_circle_source(ch):
    """(kind, name) of the max circle: ("class", class name) / ("progression", class name) / ("own", "")."""
    ci = info(ch)
    if ci is None:
        return "", ""
    if ci.progression == OWN:
        return OWN, ""
    if ci.progression:
        return "progression", ci.progression_name or ci.progression
    return "class", ci.name or ci.cid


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


