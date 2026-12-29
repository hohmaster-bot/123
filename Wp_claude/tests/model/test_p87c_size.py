"""Package 87C G1 (RULES/combat.md "The size and the dice"): the dice of a larger character. By hand from the table of the package.
Run: python Wp_claude/tests/model/test_p87c_size.py"""
import sys
from dataclasses import replace

import test_p87c_templates as t

from wp.app import attack_rows
from wp.core.effects import Effect, Status
from wp.model import size_view
from wp.rules_data import rules as rd

S = t.Suite("test_p87c_size")
BIG = Status("big", sid="big", active=True, effects=(Effect("size", 1, note="large"),))


def dice(ch, small, medium):
    with rd.using(ch):
        return attack_rows._dice(ch, type("A", (), {"dice": (small, medium)})())


@S.case("table", "one step up for each die of the table", ["1d6", "1d8", "2d6", "2d8", "3d6", "2d6", "3d6", "3d8"])
def _():
    ch = replace(t.play(t.draft()).character, statuses=(BIG,))
    return [dice(ch, "1d2", d) for d in ("1d4", "1d6", "1d8", "1d10", "1d12", "2d4", "2d6", "2d8")]


@S.case("sizes", "small takes the small die; medium its own; a Large race one step; Large by race and by a template is once", ("1d4", "1d6", "1d8", "1d8"))
def _():
    ch = t.play(t.draft()).character
    big = replace(ch, size="large")
    return (dice(replace(ch, size="small"), "1d4", "1d6"), dice(ch, "1d4", "1d6"), dice(big, "1d4", "1d6"),
            dice(replace(big, statuses=(BIG,)), "1d4", "1d6"))


@S.case("natural", "a bite of a small race (1d4) does not shrink again; under a template Large it grows by two sizes", ("1d4", "1d8"))
def _():
    ch = replace(t.play(t.draft()).character, size="small")
    return dice(ch, "1d4", "1d4"), dice(replace(ch, statuses=(BIG,)), "1d4", "1d4")


@S.case("row", "the attack row names the die before the size; AC and attack -1, CMB +1", (("2d6", "1d8"), -1, 1))
def _():
    ch = replace(t.play(t.draft()).character, statuses=(BIG,))
    with rd.using(ch):
        a = type("A", (), {"dice": ("1d6", "1d8")})()
        return (attack_rows._dice(ch, a), attack_rows._usual(ch, a)), size_view.size_mod(ch), size_view.size_cmb(ch)


if __name__ == "__main__":
    sys.exit(S.run())
