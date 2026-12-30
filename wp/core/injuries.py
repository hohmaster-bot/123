"""Trauma points (OT), injuries, stat damage (RULES/injuries.md, RULES/stats.md).

OT are changed only by player actions: taking an injury, spending comfort or
attention, or manual delete. Rest never touches OT (rest.md, injuries.md).
Pure functions: they return new values and never mutate inputs.
"""
from dataclasses import dataclass, replace
from typing import Tuple

from wp.core.damage import Pool
from wp.core.rerolls import Reroll
from wp.core.triggers import Trigger
from wp.core.effects import Effect
from wp.rules_data import rules as rd

LIGHT = "light"
MEDIUM = "medium"
HEAVY = "heavy"
HALF = rd.ref("effect.half_divisor")

# severity -> (OT removed, base healing rating RL)
SEVERITY = rd.ref("injuries.severity")

COMFORT_OT = rd.ref("injuries.comfort_ot")  # 1 comfort removes 3 OT
ATTENTION_MIN = rd.ref("injuries.attention_min")  # attention value = max(2, Str mod)


@dataclass(frozen=True)
class Injury:
    name: str
    severity: str
    heal_rating: int
    permanent: bool = False
    charges: Pool = Pool(0, 0)   # injury charges: never restored by rest
    jid: str = ""                # stable id (D7), made by the program (wp/model/ids.py, package 12 Q70)
    effects: Tuple[Effect, ...] = ()   # apply while the injury exists (package 14 D, Q89)
    triggers: Tuple[Trigger, ...] = ()   # package 36 (decision 6)
    rerolls: Tuple[Reroll, ...] = ()   # package 38 (decision 7): reroll charges this carrier grants
    halved: bool = False               # package 87C: a healer took half of its might, only once
    ignored: bool = False              # package 87C: its owner does not feel it until the end of the cycle
    text: str = ""                     # package 101, B9: what it is, in the words of the player


def acting(injury):
    """The effects of an injury that count now (package 87C): none while it is ignored, the numbers of a halved one are half,
    towards 0."""
    if injury.ignored or not injury.halved:
        return () if injury.ignored else injury.effects
    return tuple(replace(e, value=int(e.value / HALF)) if isinstance(e.value, (int, float)) and abs(e.value) > 1 else e
                 for e in injury.effects)


def attention_value(str_mod):
    """What 1 attention is worth for OT removal and RL: max(2, Str modifier)."""
    return max(ATTENTION_MIN, int(str_mod))


def take_injury(trauma, severity, name=""):
    """Take a standard injury to remove OT. Returns (new_trauma, Injury).

    Needs at least the injury's OT cost (RULES: the injury is traded for OT).
    """
    if severity not in SEVERITY:
        raise ValueError("unknown severity: %r" % (severity,))
    cost, rl = SEVERITY[severity]
    if trauma < cost:
        raise ValueError("not enough OT: need %d, have %d" % (cost, trauma))
    return trauma - cost, Injury(name=name or severity, severity=severity,
                                 heal_rating=rl)


def spend_comfort_for_ot(trauma, comfort):
    """1 comfort -> -3 OT (OT never below 0). Returns (new_trauma, new_comfort)."""
    if comfort.current < 1:
        raise ValueError("no comfort")
    if trauma <= 0:
        raise ValueError("no OT to remove")
    return max(0, trauma - COMFORT_OT), replace(comfort, current=comfort.current - 1)


def spend_attention_for_ot(trauma, attention, str_mod):
    """1 attention -> -max(2, Str mod) OT. Returns (new_trauma, new_attention)."""
    if attention.current < 1:
        raise ValueError("no attention")
    if trauma <= 0:
        raise ValueError("no OT to remove")
    return (max(0, trauma - attention_value(str_mod)),
            replace(attention, current=attention.current - 1))


def raise_heal_rating(injury, attention, str_mod):
    """1 attention -> RL + max(2, Str mod). Returns (new_injury, new_attention)."""
    if attention.current < 1:
        raise ValueError("no attention")
    return (replace(injury, heal_rating=injury.heal_rating + attention_value(str_mod)),
            replace(attention, current=attention.current - 1))


def remove_injury(injuries, index):
    """Remove an injury by hand. OT are NOT given back (buffs.md test)."""
    if not 0 <= index < len(injuries):
        raise IndexError("injury index out of range")
    return tuple(injuries[:index]) + tuple(injuries[index + 1:])


def delete_ot(trauma, n):
    """Manual OT delete (always allowed). Never below 0."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return max(0, trauma - n)


# ------------------------------------------------------------- stat damage

def damage_stat(stat, n=1):
    """Stat damage lowers CURRENT only; max stays (stats.md)."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return replace(stat, current=stat.current - n)


def restore_stat(stat, n=1):
    """Restore stat damage (e.g. short rest 1 BP -> 1 point). Never above max."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return replace(stat, current=min(stat.max, stat.current + n))


def permanent_stat_damage(stat, n=1):
    """Permanent damage (curse/injury) lowers MAX and CURRENT by n (stats.md [OWNER, corrected])."""
    if n < 0:
        raise ValueError("n must be >= 0")
    return Pool(current=stat.current - n, max=stat.max - n)


def stat_damaged(stat):
    return stat.current < stat.max
