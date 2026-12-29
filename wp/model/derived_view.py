"""All derived values of a Character in one place (D6, D18).

Everything is computed on read from base values through wp.core.*; nothing here
is stored back into the character.
"""
import math
from dataclasses import dataclass, replace
from fractions import Fraction

from wp.core import ac as acm
from wp.core import bonuses as bo
from wp.core import derived as dv
from wp.core import effects as ef
from wp.core import injuries as inj
from wp.core import pain as pn
from wp.core import skills as sk
from wp.core import temp_hp as thp
from wp.core import training as tr
from wp.core import weapons as wpn
from wp.core.damage import Pool
from wp.model import blocks as blk
from wp.model import classes as klass
from wp.model.cache import cached
from wp.model import grades
from wp.model import items as itm
from wp.model import stance_view as stv
from wp.model import records as rec
from wp.model import sheet_targets as stg
from wp.model.body_view import (armor_slowdown, is_dead, morale_bonus, pain_penalty,  # noqa: F401
                                pain_profile, pain_total, speed)
from wp.model.size_view import size_cmb, size_mod  # noqa: F401
from wp.model.load_view import (WeightView, bag_weight_l, carried_weight_l, condition_tags,  # noqa: F401
                                heavy_load, in_bag, load_status, overloaded, weight_view)
from wp.model.item_view import (  # noqa: F401  the item part (package 44 P2), re-exported
    picks, works, _equipped, _in_hands, hands_used, item_active, enchant,
    item_tab, item_durability, item_hp_max, item_hp_current, item_state, ItemView, item_view,
    armor_value, touch_value, touch_armor, shield_value, shield_held, armor_bonus, shield_bonus, SHIELD_RANK,
    SHIELD_NEED, BALANCE_SHIELDS, shield_rank, shield_proficient, ARMOR_RANK, ARMOR_NEED, is_armor,
    armor_proficient, proficient, non_proficient_penalties, shield_balance_bonus, item_effects, BROKEN_DIVISOR)
from wp.rules_data import rules as rd

# rule numbers that were inline literals (package 20: data, wp/rules_data/constants.json)
ATTENTION_LEVEL_STEP = rd.ref("attention.level_step")   # attention per cycle +1 per this many levels


# ----------------------------------------------------------------- abilities

def ability_current(ch, name):
    """Stored current score + effects with target "stat:<name>" (package 16 A2; typed bonuses, normal stacking)."""
    return stg.limited(ch, name, ch.ability(name).current + stg.stat_bonus(ch, name))      # package 87C G4: a limit


@cached
def ability_mod(ch, name):
    """Modifier from the CURRENT score (stats.md); a positive one counts as 0 while a block_stat_bonus
    effect covers this stat (package 13 B)."""
    m = dv.ability_mod(ability_current(ch, name))
    return min(0, m) if m > 0 and blk.stat_blocked(ch, name) else m


# --------------------------------------------------------------- HP, BP, bal

def hit_die_hp(ch):
    """Hit-die HP: level 1 = the die max, later levels = the value entered at level up (and
    training HP), each roll at most the die (progression.md, training.md)."""
    return sum(ch.hp_rolls)


def hit_die_cap(ch):
    """Most hit-die HP possible: die * level (training HP cannot go above it)."""
    return klass.hit_die(ch) * ch.level


def hit_dice(ch):
    """Every hit die of the sheet: the class rolls (one per level) + one die per effect "extra_hit_dice" (templates,
    races, items...; its value = the HP of that die). No level cap on extra dice (package 16 G1)."""
    extra = [e.resolve(context(ch)) for _, e in blk.active_effects(ch) if e.target == stg.EXTRA_DICE]
    return tuple(ch.hp_rolls) + tuple(d for t in ch.templates for d in t.hit_dice) + tuple(int(v) for v in extra)


def hp_max(ch):
    """Sum over the hit dice of max(1, die HP + CURRENT Con mod) (package 16 G1, owner) + race bonus + other
    bonuses + effects "hp_max"; at least 1."""
    con = ability_mod(ch, "con")
    dice = sum(max(1, d + con) for d in hit_dice(ch))
    return max(1, dice + ch.hp_race + ch.hp_bonus + stg.value(ch, "hp_max"))


def hp_pool(ch):
    return Pool(ch.hp_current, hp_max(ch))


def bp_max(ch):
    return dv.bp_cap(hp_max(ch)) + ch.bp_bonus + stg.value(ch, "bp_max")


def bp_pool(ch):
    return Pool(ch.bp_current, bp_max(ch))


def balance_max_base(ch):
    """Worn armor bonus + CURRENT BP (BP above max included: overcap, package 8 C)
    + heavy/tower shield in hand + bonuses (rest.md, training.md); parry gives none."""
    from wp.model import rule_set            # Ranniag exhaustion: the energy lost to combat hits (package 47)
    return max(0, dv.balance_max(armor_bonus(ch), ch.bp_current,
                                 ch.balance_bonus + shield_balance_bonus(ch) + stg.value(ch, "balance_max"))
               - rule_set.energy_lost(ch))


def balance_max(ch):
    """Out of combat: the normal value. In combat: the SNAPSHOT taken at start_combat (package 9 C;
    BP spent, armor on/off, Con or bonus changes do not move it) minus 1 per hit that reached the
    balance or HP (owner homerule). No snapshot (sheet built by hand): the live value."""
    if not ch.in_combat:
        return balance_max_base(ch)
    start = balance_max_base(ch) if ch.balance_cap_start is None else ch.balance_cap_start
    return max(0, start - ch.balance_cap_hits)


def balance_pool(ch):
    return Pool(ch.balance_current, balance_max(ch))


def balance_regen(ch):
    """Level + Con mod + other (incl. passive group bonus 'balance regen +1' from the
    primary attack records and Unarmed combat), min 1."""
    other = ch.balance_regen_bonus + rec.passive(ch, "balance_regen") + stg.value(ch, "balance_regen")
    return dv.balance_regen(ch.level, ability_mod(ch, "con"), other)


SPIRIT_MULT = rd.ref("spirit.multiplier")


def spirit_base(ch):
    """(level + Cha mod) * 5, never below 0 (resources.md "Spirit", owner 2026-12-10, package 61)."""
    return max(0, SPIRIT_MULT * (int(ch.level) + ability_mod(ch, "cha")))


def spirit_max(ch):
    """spirit_base, then bonuses/penalties by source; the total is never below 0."""
    base = spirit_base(ch)
    return max(0, base + sum(v for _, v in ch.spirit_bonuses) + stg.value(ch, "spirit_max"))


def spirit_pool(ch):
    return Pool(ch.spirit_current, spirit_max(ch))


ATTENTION_DRIVE_LEVEL = rd.ref("attention.drive_level")


def attention_level(ch):
    """The level the Attention per cycle reads: level + attention.level_offset (package 37: Lomit Adaptation)."""
    return ch.level + int(rd.const("attention.level_offset", ch))


def comfort_exchange_level(ch):
    """The level the comfort exchange rate reads: level + training.comfort_exchange_level_offset (package 37)."""
    return ch.level + int(rd.const("training.comfort_exchange_level_offset", ch))


def attention_per_cycle(ch):
    """1 + levels reached that are multiples of 3 + 1 per drive at level 4+ (narrative.md)."""
    return (1 + attention_level(ch) // ATTENTION_LEVEL_STEP
            + sum(1 for d in ch.drives if d.level >= ATTENTION_DRIVE_LEVEL)
            + stg.value(ch, "attention_per_cycle"))


def natives(ch):
    return sum(1 for lang in ch.languages if lang.native)


TEMP_HP_TARGET = "temp_hp"


def temp_hp_own_effects(ch):
    """Own temp HP from effects (target temp_hp: manual source rows, own feats / items; owner, package 35, Q229
    closed): the largest + the stacking ones, minus the part damage already used (temp_hp_spent); never below 0."""
    return sum(temp_hp_own_left(ch))


def temp_hp_own_max(ch):
    """(the largest, the sum of the stacking ones) of the effects of target temp_hp with a plain number."""
    ctx, blocked = context(ch), blk.blocked_types(ch, TEMP_HP_TARGET)
    found = [(e.resolve(ctx), e.stacks) for _src, e in blk.active_effects(ch) if e.target == TEMP_HP_TARGET and not e.dice
             and not ("any" in blocked or e.btype in blocked)]
    return max([0] + [n for n, stacks in found if not stacks]), sum(n for n, stacks in found if stacks)


def temp_hp_own_left(ch):
    """The same after the damage: it takes the one that stands alone first (core/temp_hp.py)."""
    alone, adding = temp_hp_own_max(ch)
    return max(0, alone - ch.temp_hp_spent), max(0, adding - max(0, ch.temp_hp_spent - alone))


def temp_hp_external(ch):
    """Temp HP held by active statuses (buffs: an external effect; shown in the statuses block, not as a source)."""
    return thp.shown(0, ch.statuses)


def temp_hp_total(ch):
    """Temp HP "by button", of the own effects and of the statuses: the largest counts, only stacking ones are added (queue task 40)."""
    alone, adding = temp_hp_own_left(ch)
    ones, more = thp.of_statuses(ch.statuses)
    return thp.total([ch.temp_hp, alone] + ones, [adding] + more)


def comfort_max(ch):
    return tr.comfort_max(ch.comfort_bonus + stg.value(ch, "comfort_max"))


def comfort_pool(ch):
    return Pool(ch.comfort_current, comfort_max(ch))


# --------------------------------------------------------------- bonuses, AC

@cached
def context(ch):
    """Values effects may read (buffs.md): the current overload and the CURRENT stat modifiers; package 36: the stat
    modifiers, the sheet numbers of formulas and the conditions are computed on first use (wp/model/formula_vars)."""
    from wp.model import formula_vars as fv
    return fv.Context(ch, {ef.OVERLOAD: ch.overload, "level": ch.level, "bab": klass.bab(ch)}, lazy_mods=True)


def feat_bonuses(ch, ctx=None):
    """Feat effects: permanent while the feat is owned (package 11 D); a stance feat's effects only while
    it is the active stance (package 12, Q74)."""
    from wp.model import ability_choice as ach       # package 48: effects on the target the player chose
    ctx = context(ch) if ctx is None else ctx
    return tuple(e.as_bonus(f.title or f.fid, ctx) for f in ch.feats if stv.feat_applies(ch, f)
                 for e in ach.effects(f))


def effect_bonuses(ch, ctx=None):
    """Typed bonuses of active statuses, owned feats and injuries (not items: their tab rules differ)."""
    ctx = context(ch) if ctx is None else ctx
    injuries = tuple(e.as_bonus(j.name or j.jid, ctx) for j in ch.injuries for e in inj.acting(j))   # package 14 D
    extra = tuple(e.as_bonus(src, ctx) for src, effects in other_sources(ch) for e in effects)   # quirks, templates
    return tuple(ef.bonuses_from(ch.statuses, ctx)) + feat_bonuses(ch, ctx) + injuries + extra


def other_sources(ch):
    """(source id, effects) of quirks that are not burned and of templates (package 16 F, G6)."""
    from wp.model import source_row          # manual source rows of sheet numbers (package 34)
    from wp.model import training_taken      # catalog trainings, N units = N times (package 37)
    from wp.model import rule_set            # the effects of the rule set (package 47)
    from wp.model import style_lines         # the working lines of a combat style (package 83 D1)
    from wp.model import organisations       # the bonus of the one brand (package 84 A2)
    return ([(q.kid, q.effects) for q in ch.quirks if not q.burned]
            + [(t.tid, t.effects) for t in ch.templates] + source_row.effects(ch.source_rows)
            + training_taken.effects(ch.trainings) + rule_set.sources(ch) + style_lines.sources(ch)
            + organisations.sources(ch))


@cached
def all_bonuses(ch):
    """Typed bonuses from statuses, feats, items, morale and pain."""
    out = list(effect_bonuses(ch))
    out += item_effects(ch)
    out.append(bo.morale(morale_bonus(ch)))
    out.append(pn.penalty_bonus(pain_total(ch), pain_profile(ch)))
    return tuple(out)


def total(ch, target, weapon=None, skill=None):
    sub = bo.skill_target(skill) if skill is not None else None
    return bo.total(blk.unblocked(ch, all_bonuses(ch), target, sub), target, weapon, skill)


def ac_input(ch, flank_drops_shield=True, shield_enabled=True):
    eq = _equipped(ch)
    caps = [it.max_dex for it in eq if it.max_dex is not None]
    # parry = armor proficiency + odd levels + tower shield grade (training.md) + weapon mastery picks (weapons.md)
    parry = acm.base_parry(grades.armor(ch), ch.level, grades.shield(ch)) + rec.passive(ch, "parry") + stg.value(ch, "parry")
    return acm.AcInput(dex_mod=ability_mod(ch, "dex"), armor=armor_bonus(ch), parry=parry,
                       natural=max([it.natural for it in eq] or [0]), natural_more=max(0, stg.value(ch, "natural_armor_enhancement")),
                       natural_bonus=max([0] + [n for _src, n, _note in stg.entries(ch, "natural_armor_bonus")]),
                       shield=0 if stg.value(ch, "shield_off") > 0 else shield_bonus(ch),
                       size_mod=size_mod(ch), max_dex=min(caps) + stg.value(ch, "max_dex") if caps else None,
                       overloaded=heavy_load(ch), shield_enabled=shield_enabled, touch_armor=touch_armor(ch),
                       flank_drops_shield=flank_drops_shield, touch_shield=stg.value(ch, "touch_shield") > 0,
                       bonuses=tuple(b for b in all_bonuses(ch) if b.target == bo.AC),
                       blocked=frozenset(blk.blocked_types(ch, bo.AC)))


def ac(ch, mode=acm.FRONT, from_shield_side=False, flank_drops_shield=True, shield_enabled=True):
    """AC for one direction. flank_drops_shield: checkbox (default on); shield_enabled=False after an
    attack with the shield (no shield bonus until the next turn, AttackView.drops_shield_ac)."""
    if mode == acm.FLANK and blk.cannot_be_flanked(ch):
        mode = acm.FRONT               # cannot_be_flanked: a flank attack is a front attack (package 13 B)
    return acm.ac(ac_input(ch, flank_drops_shield, shield_enabled), mode, from_shield_side)


# -------------------------------------------------------------------- skills

def skill(ch, name):
    """The skill with the tier it counts as (package 49, Q365: a familiar skill counts as specialized)."""
    from wp.model import ability_choice as ach
    for s in ach.skills(ch):
        if s.name == name:
            return s
    raise KeyError("no skill %r" % (name,))


def item_skill_penalty(ch):
    """Penalty to Str/Dex skills (gear.md 'Armor'): worn items + shields held in a hand (a shield
    counts as armor, package 8 R4); masterwork -1 smaller, broken doubled (items.skill_penalty)."""
    held = [it for it in _in_hands(ch) if not itm.on_doll(it) and rec.is_shield(it)]
    pen = sum(itm.skill_penalty(it, picks(ch, it)) for it in _equipped(ch) + held)
    return min(0, pen + stg.value(ch, "armor_skill_penalty")) if pen < 0 else pen


LOAD_ARMOR_PENALTY = rd.ref("load.heavy_armor_penalty")


LOAD_PENALTY_STATS = ("str", "dex")      # package 63 (owner 2026-12-14, Q441 changed): Sil and Lov skills only


def load_skill_penalty(ch, s=None):
    """Package 61 (owner 2026-12-10, gear.md "Weight"): the heavy load makes the armor check penalty worse by 2.
    Package 63 (Q441 changed): ONLY for the skills based on Str and Dex (s = the skill; s None = the general number)."""
    if s is not None and s.stat not in LOAD_PENALTY_STATS:
        return 0
    return int(LOAD_ARMOR_PENALTY) if heavy_load(ch) else 0


def armor_skill_penalty(ch):
    """The armor check penalty of the skills that take it: the items part + the heavy load part."""
    return item_skill_penalty(ch) + load_skill_penalty(ch)


CRAFT, CRAFT_TRAINED = "craft_", "craft_trained"      # package 89B: a bonus to every advanced or specialised craft


def craft_bonuses(ch, s):
    """What an effect gives every craft the character has advanced or specialised."""
    if not s.name.startswith(CRAFT) or s.tier not in (sk.ADVANCED, sk.SPECIALIZED):
        return ()
    return tuple(b for b in all_bonuses(ch) if b.target == CRAFT_TRAINED)


def skill_bonus(ch, name):
    """Package 63: the items part of the armor penalty goes to the skills that take it (armor_penalty_applies); the
    heavy load part to the Str / Dex skills (load_skill_penalty)."""
    return skill_value(ch, skill(ch, name))


def skill_value(ch, s):
    """The same number of any skill, also of one that is not on the sheet (untrained)."""
    return sk.roll_bonus(s, ch.level, ability_mod(ch, s.stat), total(ch, bo.SKILL, skill=s.name),
                         item_skill_penalty(ch)) + load_skill_penalty(ch, s) + sum(b.value for b in craft_bonuses(ch, s))


# ------------------------------------------------------------------- weapons

def weapon_level(ch, wid):
    return wpn.level(ch.weapon_catalog(), wid)


from wp.model.sheet_numbers import (at_base, base_buffs, base_slots, base_used, base_view, comfort_rate_bonus,  # noqa: E402,F401
                                    mana_max, mana_pool, reaction_penalty, reactions, slot_pool, slot_pools)
