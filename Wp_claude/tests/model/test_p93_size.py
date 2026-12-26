"""Package 93 point 3.1 (owner Q663): the size counts in the general numbers of melee and ranged attack too: small +1,
medium 0, large -1. Numbers by hand from RULES/combat.md.
Run: python Wp_claude/tests/model/test_p93_size.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.model import screen_view as scr  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p93_size")


def totals(size):
    ch = replace(Character(), size=size)
    return tuple(scr.attack_number(ch, kind)["total"] for kind in ("melee", "ranged"))


@S.case("size", "BAB 0, stats 10: the general numbers are the size alone", ((1, 1), (0, 0), (-1, -1)))
def _():
    return totals("small"), totals("medium"), totals("large")


@S.case("line", "the line of the size is named in the sources, and a medium one has none", (True, False))
def _():
    has = lambda size: any(k == "size" for k, _v in scr.attack_number(replace(Character(), size=size), "melee")["lines"])
    return has("large"), has("medium")


if __name__ == "__main__":
    sys.exit(S.run())
