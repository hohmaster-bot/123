"""The dice of a weapon one step of size up or down (queue task 40, points 3 and 4; RULES/combat.md "The size and the dice"). Pure.

The table is the constant size.die_ladder (1d2 1d3 1d4 1d6 1d8 1d10 2d6 2d8 3d6 ...); a die that is not in it counts as the one of
size.die_like (1d12 = 2d6). A step of size is one place of the table for whoever is small (or smaller) before it and for a die of 1d6 or
less, else two places; down it is the same way back."""
from wp.core import derived as dv
from wp.core import dice as dc
from wp.rules_data import rules as rd

MEDIUM = dv.LADDER.index("medium")


def _parts(die):
    """(the die, the number after it): "1d8+2" -> ("1d8", "+2")."""
    d = dc.parse(die)
    return "%dd%d" % (d.count, d.size), "%+d" % d.bonus if d.bonus else ""


def _move(die, places):
    ladder = rd.const("size.die_ladder")
    die = rd.const("size.die_like").get(die, die)
    if die not in ladder:
        return die
    return ladder[max(0, min(len(ladder) - 1, ladder.index(die) + places))]


def _short(die, last):
    ladder = rd.const("size.die_ladder")
    die = rd.const("size.die_like").get(die, die)
    return die in ladder and ladder.index(die) <= ladder.index(last)


def up(die, here):
    """here = the place of the size (derived.LADDER) before the step."""
    if here < MEDIUM or _short(die, rd.const("size.die_one_up")):
        return _move(die, 1)
    return rd.const("special.die_next").get(die) or _move(_move(die, 1), 1)


def down(die, here):
    if here <= MEDIUM or _short(die, rd.const("size.die_one_down")):
        return _move(die, -1)
    return _move(_move(die, -1), -1)


def walk(die, here, there):
    """The die written for the size `here` as it is for `there`."""
    known = die in rd.const("size.die_ladder")
    if here == there or not known and not dc.valid(die):
        return die
    die, more = (die, "") if known else _parts(die)
    while here != there:
        die = up(die, here) if there > here else down(die, here)
        here += 1 if there > here else -1
    return die + more


def of_weapon(small, medium, own, there):
    """The die of a thing with these two columns for somebody of the size `there`; one column (an attack of the body) is written for the
    size of its owner (`own`: the race) up to medium."""
    if small == medium or not medium or not small:
        return walk(medium or small, min(own, MEDIUM), there)
    return walk(small, MEDIUM - 1, there) if there < MEDIUM else walk(medium, MEDIUM, there)
