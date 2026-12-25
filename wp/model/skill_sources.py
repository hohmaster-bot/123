"""Package 58 (GP24): the Sources of a skill bonus (the number "skill:<name>" of the Sources window): one row per part
of skills.roll_bonus (RULES/skills.md): the ranks (a specialized skill: at least the level), the key ability modifier,
the advanced / specialized bonus, the armor penalty (when it applies) and every typed bonus of the skill named by its
record (D-SRC: the feat, item, status, race ability ... that gives it; the stacking is shown as in the other numbers).
The total equals derived_view.skill_bonus. A view never raises (GOTCHAS): an unknown skill gives no rows.
"""
from wp.core import bonuses as bo
from wp.core import skills as sk
from wp.model import blocks as blk
from wp.model import derived_view as dv

PREFIX = "skill:"
RULE_FILE = "skills.md"


def known(ch, number):
    if not number.startswith(PREFIX):
        return False
    try:
        dv.skill(ch, number[len(PREFIX):])
    except KeyError:
        return False
    return True


def bonuses(ch, name):
    """The typed bonuses that count for the skill (the same filter as derived_view.total(SKILL, skill=name))."""
    sub = bo.skill_target(name)
    return [b for b in blk.unblocked(ch, dv.all_bonuses(ch), bo.SKILL, sub) if bo.applies(b, bo.SKILL, skill=name)]


def view(ch, name):
    """(total, rows) of the skill `name`."""
    from wp.model import sources as src
    try:
        s = dv.skill(ch, name)
    except KeyError:
        return 0, []
    stat_mod = dv.ability_mod(ch, s.stat)
    rows = [src.rule_row("skill_ranks", sk.effective_ranks(s, ch.level), RULE_FILE),
            src._row("skill_stat", "stat." + s.stat, src.RULE, stat_mod, derived=True, rule=RULE_FILE)]
    if s.tier in (sk.ADVANCED, sk.SPECIALIZED):
        rows.append(src.rule_row("skill_tier", sk.ADVANCED_ROLL_BONUS, RULE_FILE))
    if s.armor_penalty_applies:
        pen = dv.item_skill_penalty(ch)
        if pen:
            rows.append(src.rule_row("skill_armor", pen, "gear.md"))
    load = dv.load_skill_penalty(ch, s)
    if load:                           # package 61: the heavy load part is named (package 63: Str / Dex skills only)
        rows.append(src.rule_row("heavy_load", load, "gear.md"))
    rows += src.effect_rows(ch, list(bonuses(ch, name)) + list(dv.craft_bonuses(ch, s)))
    return dv.skill_bonus(ch, name), rows
