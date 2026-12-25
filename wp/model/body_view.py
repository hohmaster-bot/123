"""Pain, morale, size and speed of a character (RULES/resources.md, defense.md, combat.md). Computed on read
(D6). Split out of derived_view (module size); derived_view re-exports these names."""
import math
from dataclasses import replace
from fractions import Fraction

from wp.core import bonuses as bo
from wp.core import derived as dv
from wp.core import pain as pn
from wp.model import derived_view as dvw


def damage_per_pain(ch, kind=""):
    """The effects damage_per_pain of an attack kind (package 37): unscoped ones always, "melee" / "ranged" ones only
    for that kind ("" = the unscoped ones only); typed stacking like every target."""
    from wp.core import bonuses as bo
    from wp.model import blocks as blk
    from wp.model import derived_view as dvw2
    ctx = dvw2.context(ch)
    bs = [e.as_bonus(src, ctx) for src, e in blk.active_effects(ch)
          if e.target == "damage_per_pain" and e.scope in ("", kind)]
    return bo.stack(bs)


def pain_total(ch):
    """The effective pain: the entries + the pain from HP below 0, lowered by the rule switch pain_reduction (pkg 36)."""
    from wp.model import sheet_targets as stg
    return max(0, pn.total_pain(ch.pain, ch.hp_current) - stg.value(ch, "pain_reduction"))


def pain_profile(ch):
    """The pain profile with the rule switch ignore_pain applied: it REUSES PainProfile.no_penalty (pain gives no
    penalty, the pain count and death stay; package 14 G)."""
    from wp.model import sheet_targets as stg
    p = ch.pain_profile
    # effect targets (package 17, Q125): death cap, penalty per pain, damage per pain
    p = replace(p, cap=p.cap + stg.value(ch, "pain_cap"),
                penalty_per_pain=max(0, p.penalty_per_pain + stg.value(ch, "pain_penalty_per_pain")),
                damage_per_pain=p.damage_per_pain + damage_per_pain(ch, ""))
    if ch.rules_settings.ignore_pain and not p.no_penalty:
        return replace(p, no_penalty=True)
    return p


def pain_penalty(ch):
    return pn.penalty(pain_total(ch), pain_profile(ch))


def is_dead(ch):
    return pn.is_dead(pain_total(ch), pain_profile(ch))


def morale_bonus(ch):
    """ignore_negative_morale (rule switch, package 14 G): a negative scale counts as 0."""
    from wp.model import sheet_targets as stg
    scale = ch.morale_scale + stg.value(ch, "morale_scale")    # "count morale X higher" (defense.md, package 17)
    if ch.rules_settings.ignore_negative_morale:
        scale = max(0, scale)
    if scale < 0:                       # package 87C: the penalty alone is so many grades smaller
        scale = min(0, scale + max(0, stg.value(ch, "morale_penalty_less")))
    return dv.morale_bonus(scale, ch.in_combat)


SIZE, MEDIUM = "size", "medium"       # effect target (package 87C): the size itself, its word in the note
SIZE_CATEGORY = "size_category"        # effect target (package 89B): so many categories larger; the largest one counts


def size_steps(ch):
    """The categories an effect makes the character larger by: they do not add up, the larger one counts."""
    from wp.model import sheet_targets as stg
    return max([0] + [int(v) for _src, v, _note in stg.entries(ch, SIZE_CATEGORY)])


def size(ch):
    """The size that counts now: the stored one (of the race) or the larger one an effect says ("size", the word in its note:
    a template), and what makes it larger, never beyond the last one."""
    from wp.model import sheet_targets as stg
    said = [dv.SIZES.index(note) for _src, _v, note in stg.entries(ch, SIZE) if note in dv.SIZES] if stg._has(ch, SIZE) else []
    return dv.SIZES[min(len(dv.SIZES) - 1, max([dv.SIZES.index(ch.size)] + said) + size_steps(ch))]


def die_steps(ch, small, medium):
    """(the die, the steps up) of a weapon with these two dice in the hands of this character (package 87C G1): small takes
    the small one; every size above medium is one step. An attack of the body has one die, written for the size of the race up
    to medium."""
    here, own = dv.SIZES.index(size(ch)), dv.SIZES.index(ch.size)
    middle = dv.SIZES.index(MEDIUM)
    if small == medium or not medium:
        return small, here - min(own, middle)
    return (small, 0) if here < middle and small else (medium, max(0, here - middle))


def size_mod(ch):
    """Size to attack and AC: small +1, medium 0, large -1, huge -2 (combat.md)."""
    return dv.size_mod(size(ch))


def size_cmb(ch):
    """Size to CMB and CMD: small -1, medium 0, large +1, huge +2 (opposite sign, combat.md)."""
    return dv.size_cmb(size(ch))


def armor_slowdown(ch):
    """Slowdown of the worn armor (on the doll and working, the same items as the armor bonus; the largest
    one counts, like the armor bonus), minus effects "armor_slowdown_reduction" (value "all" = none left)."""
    pen = max([it.speed_penalty_ft for it in dvw._equipped(ch)] or [0])
    return dv.armor_slowdown(pen, dvw.total(ch, bo.SLOWDOWN_REDUCTION))


def speed(ch):
    """Speed in feet = race base speed + typed bonuses (target "speed": items, abilities, statuses,
    feats) - armor slowdown + heavy load -10 ft (gear.md, package 61: above the light threshold); then *
    speed_multiplier, rounded down (rule switch, pkg 14 G)."""
    s = dv.speed(ch.base_speed, dvw.total(ch, bo.SPEED), dvw.heavy_load(ch), armor_slowdown(ch))
    return int(math.floor(s * Fraction(str(ch.rules_settings.speed_multiplier))))
