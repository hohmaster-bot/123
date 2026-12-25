"""A level of a weapon group as a gift (package 87C G5; RULES/weapons.md "A group as a gift"). THE one place of the rule, for
templates, classes and professionalism.

"You get a group at Skilled": a group below that level becomes Skilled; it has it already or more: +2 steps. `upto` = the limit of
the result. "You raise it to Specialist II" (raised): up to that level, never down. The steps are fixed at the level the group
had when the gift came: the level of a group = what was trained + what was given, training goes on from the total.
"""
from wp.core import weapons as wpn
from wp.rules_data import rules as rd

AT = rd.ref("weapons.gift_at")
MORE = rd.ref("weapons.gift_more")


def reached(level, at=0, upto=0, raised=0):
    """The level after the gift. at: the level it gives (0 = the usual one); upto: the limit; raised: "up to that level"."""
    level, at = int(level), int(at) or int(AT)
    got = at if level < at else level + int(MORE)
    if upto:
        got = min(got, int(upto))
    return min(int(wpn.MAX_LEVEL), max(level, got, int(raised)))


def steps(was, at=0, upto=0, raised=0):
    return reached(was, at, upto, raised) - int(was)


def growing(own, was, level):
    """The level of one weapon whose gift grows with the class ("Skilled and one more for every two levels"): the steps above
    Skilled are added to the gift. was < 0: chosen by a version that did not keep the level then: the higher one counts."""
    if level <= 0 or was < 0:
        return max(int(own), int(level))
    over = max(0, int(level) - int(AT))
    return min(int(wpn.MAX_LEVEL), int(own) + steps(was, min(int(level), int(AT))) + over)
