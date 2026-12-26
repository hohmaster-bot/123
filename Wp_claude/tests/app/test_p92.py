"""Package 92: what the full test as a player found. Expected values by hand from the package and RULES.
Run: python Wp_claude/tests/app/test_p92.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")]
from _runner import Suite  # noqa: E402
import test_p88c as c  # noqa: E402

from wp.app import creation_view as cv  # noqa: E402

S = Suite("test_p92")
GODBOUND = {"mekhanik", "reindzher", "skaut"}


def seen(rules, chosen="koldun"):
    s = c.draft(chosen, 1, rules=rules)
    return sorted(GODBOUND & {row[0] for row in cv.classes(s)})


@S.case("classes", "the creation offers the classes of the rule set, like the races: those of Godbound only in Godbound; the common ones everywhere",
        (["mekhanik", "reindzher", "skaut"], [], [], True))
def _():
    common = all({"koldun", "volshebnik", "otstupnik"} <= {r[0] for r in cv.classes(c.draft("koldun", 1, rules=x))} for x in ("ranniag", "classic"))
    return seen("godbound"), seen("ranniag"), seen("classic"), common


@S.case("chosen", "a class chosen before the rule set was changed stays in the list, the others of it do not come", ["skaut"])
def _():
    return seen("ranniag", "skaut")


if __name__ == "__main__":
    sys.exit(S.run())
