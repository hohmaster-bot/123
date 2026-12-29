"""Temporary HP of several sources (owner 28 Dec 2026, queue task 40; RULES/resources.md "HP and temp HP"): they do not add up,
the largest counts; only those whose text says that they stack are added to it. Pure functions.

alone / adding: what the sources still have. The ones that do not add lie over each other: damage takes the same from every one of
them, so a smaller one does not come back when the larger is spent; what is left of the damage goes to the adding ones in order.
A status gives by dice through an effect of target temp_hp with `dice`: dice + value (a formula) = one number the player rolls."""
from wp.core import effects as ef


def total(alone, adding):
    return max([0] + [int(n) for n in alone]) + sum(max(0, int(n)) for n in adding)


def by_dice(status):
    """The effects of a status that give temporary HP by dice: nobody counts them, the number is typed or read at the start."""
    return tuple(e for e in ef.effects_of(status) if e.target == ef.TEMP_HP and e.dice)


def adds(status):
    """Does the text of the status say that its temporary HP stack."""
    return status.temp_hp_stacks or any(e.stacks for e in by_dice(status))


def of_statuses(statuses):
    """(alone, adding) of the active statuses."""
    on = [s for s in statuses if s.active and s.temp_hp_left]
    return [s.temp_hp_left for s in on if not adds(s)], [s.temp_hp_left for s in on if adds(s)]


def shown(button, statuses):
    """The number of a card that has only the typed ones and those of its statuses (a creature)."""
    alone, adding = of_statuses(statuses)
    return total([button] + alone, adding)


def spend(used, alone, adding):
    """(the damage to every one that stands alone, the lists that are left)."""
    off = min(used, max([0] + list(alone)))
    rest, out = used - off, []
    for n in adding:
        take = min(rest, n)
        rest -= take
        out.append(n - take)
    return off, [max(0, n - off) for n in alone], out


def given(status):
    """What the one-time part of the status gives by a plain number."""
    return ef.apply_one_shot(status, 0)


def spent_after_start(before_left, after_max, new):
    """The counter of the own temporary HP already used (Character.temp_hp_spent) when a status with a plain number starts: the new one
    is whole, the older ones stay as they are. Each: (the largest, the sum of the adding ones)."""
    want = max(before_left[0], new[0])
    if want:
        return max(0, after_max[0] - want)
    return max(0, sum(after_max) - before_left[1] - new[1])
