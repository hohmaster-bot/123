"""Iterative attack penalty (RULES/combat.md "Attack tag and iteration", package 16 C).

A separate NEGATIVE bonus line "iterative", never typed by the player: computed from Character.iterative_count
(attacks already used in this round's series, combat state).
- step: AttackRecord.iterative_step if set, else rules_settings.iterative_step (data, default -5);
  effects "iterative_penalty" make every step smaller: step = min(0, step + value) (value 2: -5 -> -3).
- penalty of the next attack = step * factor of its number (constants attack.iterative_factors: 0, 1, 2, 4; the last
  one stays for every later attack - the owner, 2026-12-22: "-20 is the last").
- an effective status with ignores_iterative, or any effect "no_iterative" (package 83 D5): no penalty.
- use_attack +1 to the counter; the zero-initiative tick (new round) and end_combat reset it; set_iterative_count
  sets it by hand.
Effect.when_iterative is stored only (no formula is defined for it yet, package 16 C).
"""
from wp.core import effects as ef
from wp.model import blocks as blk
from wp.model import counted
from wp.model import sheet_targets as stg
from wp.rules_data import rules as rd

TARGET = "iterative_penalty"


def step(ch, record=None):
    base = ch.rules_settings.iterative_step
    if record is not None and record.iterative_step is not None:
        base = record.iterative_step
    return min(0, int(base) + stg.value(ch, TARGET))


def factor(count, ch=None):
    """How many steps the attack after `count` attacks of the series takes."""
    steps = rd.const("attack.iterative_factors", ch)
    return int(steps[min(max(0, int(count)), len(steps) - 1)])


def choices(ch):
    """The penalties of the rule, one a button: the first attack of a round, the second ... the last one stays."""
    return tuple(factor(n, ch) * step(ch) for n in range(len(rd.const("attack.iterative_factors", ch))))


def limits(ch):
    """Package 87A M7: "at most -2" of the statuses that are on ([] = no limit)."""
    return [-s.iterative_limit for s in ch.statuses if s.iterative_limit > 0 and ef.is_effective(s)]


def penalty(ch, record=None, count=None):
    """Penalty of the NEXT attack with this record (0 for the first attack of the series)."""
    ch = counted.view(ch, record.group if record is not None else None)      # package 84
    if ef.ignores_iterative(ch.statuses) or blk.no_iterative(ch):
        return 0
    n = ch.iterative_count if count is None else int(count)
    return max([factor(n, ch) * step(ch, record)] + limits(ch))
