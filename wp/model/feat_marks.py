"""Mechanisms of the feats (queue task 65; RULES/training.md "Feats that count"). Data names the target or the flag, never a feat here.

Flags: OFF_STR = the other hand strikes with the whole Str; OFF_MORE = one more strike of the other hand in a pair (each feat one);
DIEHARD = the state "tough nut" by itself; BASH = the shield keeps its bonus after a blow with it. Effect targets: "shield_bonus" = added to the bonus of the shield in the hand itself;
"cmd_shield:<word of the kind>" = the shield of this kind counts for the CMD too, without its enchantment; "crit" = the
confirmation of a crit; "crit_double:<group>" = the base range of the crit doubled for a weapon group; "base_dice_damage" /
"base_dice_confirm" = for each time the base dice are added once more (Special.base_dice); "heal_taken" = added to every healing."""
from dataclasses import replace

from wp.catalog.feats_catalog import has_flag
from wp.core import weapons as wpn
from wp.model import records as rec
from wp.rules_data import rules as rd

OFF_STR, OFF_MORE, DIEHARD, BASH = "off_full_str", ("twf_2", "twf_3"), "diehard", "shield_kept"
SHIELD, CMD_SHIELD, CONFIRM, DOUBLE = "shield_bonus", "cmd_shield:", "crit", "crit_double:"
DICE_DAMAGE, DICE_CONFIRM, HEAL = "base_dice_damage", "base_dice_confirm", "heal_taken"
BUCKLER = "buckler"


def _value(ch, target):
    from wp.model import sheet_targets as stg
    return stg.value(ch, target)


def traits(ch):
    """The traits below 0 HP: what the sheet says and what a feat gives."""
    return replace(ch.traits, diehard=True, auto_stabilize=True) if has_flag(ch, DIEHARD) else ch.traits


def off_strikes(ch):
    """How many more strikes the other hand has in a pair."""
    return sum(1 for flag in OFF_MORE if has_flag(ch, flag))


def shield_focus(ch, it):
    """What is added to the bonus of this shield; nothing for a thing that is no shield."""
    return max(0, _value(ch, SHIELD)) if rec.is_shield(it) else 0


def shield_kind(it):
    """light / heavy / tower as on its card; a buckler is a light shield with its own name."""
    name = it.name.casefold()
    return BUCKLER if any(w in name for w in rd.const("shield.buckler_names").values()) else it.shield_type


def cmd_shield(ch):
    """The largest bonus a shield in the hand gives to the CMD: its base and the focus, not the enchantment."""
    from wp.model import derived_view as dv
    from wp.model import items as itm
    from wp.model import item_view as iv
    words, best = rd.const("shield.kind_words", ch), 0
    for it in ch.items:
        if itm.in_hand(it) and rec.is_shield(it) and _value(ch, CMD_SHIELD + words.get(shield_kind(it), "")) > 0:
            base = iv.shield_base(it, dv.picks(ch, it))
            best = max(best, base + shield_focus(ch, it) if base else 0)
    return best


def crit_doubled(ch, gid):
    """Is the base range of the crit doubled for this group (or a group above it)?"""
    from wp.model import blocks as blk
    wanted = {e.target[len(DOUBLE):] for _src, e in blk.active_effects(ch) if e.target.startswith(DOUBLE)}
    if not wanted:
        return False
    catalog = ch.weapon_catalog()
    return bool(wanted & ({gid} | set(wpn.ancestors(catalog, gid) if gid in catalog else ())))


def healed(ch, n):
    """A healing of n HP with what a feat adds to it; no healing stays none."""
    return n + max(0, _value(ch, HEAL)) if n > 0 else n
