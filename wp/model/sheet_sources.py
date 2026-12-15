"""Package 66 (part B): the Sources of the numbers that only the read-only character sheet shows on their own (the
number "sheet:<id>" of the Sources window, read-only like "skill:<name>"): the BP maximum, the balance recovery, the
parry, the touch AC, the BAB, the HP of a short rest (the owner's sheet: "HP for 1 BP") and the professionalism.

No number is computed here in a new way: every total is the derived value the engine itself uses (bp_max,
balance_regen, ac_input(...).parry, the touch mode of ac_zones_view, classes.bab, the free heal of the short rest with
the rest rules of restores.rest_gain) and the rows name its parts; a limit of the rules (at least 1, never
below 0) is the row "floor", so the rows always add up (RULES/resources.md, rest.md, defense.md, training.md, progression.md).
"""
from wp.core import ac as acm
from wp.core import derived as core_dv
from wp.model import classes as klass
from wp.model import derived_view as dv
from wp.model import records as rec
from wp.model import sheet_targets as stg
from wp.rules_data import rules as rd

PREFIX = "sheet:"


def _bp_max(ch, src):
    rows = [src.rule_row("bp_cap", core_dv.bp_cap(dv.hp_max(ch)), "rest.md")]
    if ch.bp_bonus:
        rows.append(src.stored_row("bp_bonus", ch.bp_bonus))
    return dv.bp_max(ch), rows + src.effect_rows(ch, src.target_bonuses(ch, "bp_max"))


def _passive(ch, src, key):
    v = rec.passive(ch, key)
    return [src.rule_row("weapon_mastery", v, "weapons.md")] if v else []


def _balance_regen(ch, src):
    rows = [src.rule_row("level", ch.level, "resources.md"),
            src._row("stat_con", "stat.con", src.RULE, dv.ability_mod(ch, "con"), derived=True, rule="resources.md")]
    if ch.balance_regen_bonus:
        rows.append(src.stored_row("balance_regen_bonus", ch.balance_regen_bonus))
    rows += _passive(ch, src, "balance_regen")
    return dv.balance_regen(ch), rows + src.effect_rows(ch, src.target_bonuses(ch, "balance_regen"))


def _parry(ch, src):
    grade = acm.ARMOR_GRADE_PARRY[ch.armor_grade]
    odd = acm.odd_level_parry(ch.level)
    rows = [src.rule_row("armor_grade", grade, "training.md")]
    if odd:
        rows.append(src.rule_row("odd_levels", odd, "training.md"))
    tower = acm.base_parry(ch.armor_grade, ch.level, ch.shield_grade) - grade - odd
    if tower:
        rows.append(src.rule_row("tower_grade", tower, "training.md"))
    rows += _passive(ch, src, "parry")
    return dv.ac_input(ch).parry, rows + src.effect_rows(ch, src.target_bonuses(ch, "parry"))


def _touch(ch, src):
    from wp.model import ac_zones_view as zv
    rows = [src.rule_row("ac_base", rd.const("ac.base"), "defense.md")]
    for layer, value in acm.layer_parts(dv.ac_input(ch), touch=True):
        if value:
            rows.append(src._row("layer_" + layer, "layer." + layer, src.RULE, value, derived=True,
                                 rule="defense_layers.md"))
    return zv.modes(ch)[acm.TOUCH], rows


def _bab(ch, src):
    ci, total = klass.info(ch), klass.bab(ch)
    if ci is None:
        return total, [src.stored_row("bab_stored", total)]
    if ch.bab_override is not None and not ci.typed_numbers:
        return total, [src.stored_row("bab_override", total)]
    rows = [src.class_row(ch, total - (ch.bab if ci.typed_numbers else 0))]
    if ci.typed_numbers and ch.bab:
        rows.append(src.stored_row("bab_stored", ch.bab))
    return total, rows


def _rest_heal(ch, src):
    from wp.core import rest
    from wp.model import bridge, restores
    heal = stg.value(ch, "short_rest_heal")
    free = rest.start_short_rest(bridge.to_rest(ch), heal_bonus=heal).free_heal
    total = restores.rest_gain(ch, free)
    rows = [src.rule_row("short_rest_free", rest.free_heal_amount(ch.level), "rest.md")]
    rows += src.effect_rows(ch, src.target_bonuses(ch, "short_rest_heal"))
    if total != free:
        rows.append(src.rule_row("rest_regen", total - free, "rest.md"))
    return total, rows


def _professionalism(ch, src):
    return int(ch.professionalism), [src.stored_row("professionalism", ch.professionalism)]


BUILD = {"bp_max": _bp_max, "balance_regen": _balance_regen, "parry": _parry, "touch": _touch, "bab": _bab,
         "rest_heal": _rest_heal, "professionalism": _professionalism}


def known(ch, number):
    return number.startswith(PREFIX) and number[len(PREFIX):] in BUILD


def view(ch, name):
    """(total, rows) of the sheet number `name`; the counted rows add up to the total."""
    from wp.model import sources as src
    if name not in BUILD:
        return 0, []
    total, rows = BUILD[name](ch, src)
    return int(total), src._floor(rows, int(total))
