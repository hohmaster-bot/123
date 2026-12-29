"""Package 100 (queue task 80, C): a drive goes straight to a level, every step paid (RULES/narrative.md: +1 = 3 comfort, -1 = 2), the record of a
type is made by the first press. Expected numbers by hand. ASCII only.
Run: python Wp_claude/tests/model/test_p100_drives.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.commands.base import CommandError, dispatch  # noqa: E402
from wp.commands.drive_cmds import drive_view  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p100_drives")


def hero(comfort, level=None):
    ch = replace(Character(), comfort_current=comfort)
    return ch if level is None else dispatch(ch, "add_drive", dtype="growth", level=level).state


def go(ch, **params):
    try:
        got = dispatch(ch, "drive_to_level", **params).state
        return got.drives[0].level, got.comfort_current
    except CommandError as e:
        return e.reason


@S.case("up", "0 to 2 with 6 comfort = level 2, comfort 0; the type had no record before", (2, 0))
def _():
    return go(hero(6), dtype="growth", level=2)


@S.case("short", "with 5 comfort it is refused, nothing is spent and no record is made", ("not_enough_comfort", 5, 0))
def _():
    ch = hero(5)
    return go(ch, dtype="growth", level=2), ch.comfort_current, len(ch.drives)


@S.case("down", "4 to 2 costs 4", (2, 3))
def _():
    ch = hero(7, 4)
    return go(ch, did=ch.drives[0].did, level=2)


@S.case("free", "the editor mode costs nothing", (5, 0))
def _():
    ch = hero(0, 1)
    return go(ch, did=ch.drives[0].did, level=5, free=True)


@S.case("range", "a level is 0..5", ("out_of_range", "out_of_range"))
def _():
    ch = hero(100, 1)
    return go(ch, did=ch.drives[0].did, level=6), go(ch, did=ch.drives[0].did, level=-1)


@S.case("bonus", "levels 0 and 1 give nothing, 2 to 5 have their words", ["", ""] + ["drive_level.%d.bonus" % n for n in (2, 3, 4, 5)])
def _():
    return [drive_view(ch, ch.drives[0])["bonus_text"] for ch in (hero(0, n) for n in range(6))]


if __name__ == "__main__":
    sys.exit(S.run())
