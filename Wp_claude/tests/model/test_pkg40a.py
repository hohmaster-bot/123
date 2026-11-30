"""Package 40 P1 (owner decision 7): comfort is a resource of the value editor like the others: set_value /
adjust_value change comfort_current (journal, undo). Numbers by hand from RULES/resources.md "Comfort" (max
5 + 5 * level; level 1 -> 10; a manual set is not clamped) and "Over max".
Run: python Wp_claude/tests/model/test_pkg40a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_pkg40a")


def session():
    import tempfile
    tmp = tempfile.mkdtemp(prefix="wp_p40a_")
    s = Session(os.path.join(tmp, "characters"), os.path.join(tmp, "settings"))
    s.new("Hero", Character(comfort_current=3))
    return s


def cur(s):
    return s.view("resources")["comfort"]["current"]


def _flow():
    s = session()
    out = [cur(s), s.view("resources")["comfort"]["max"]]
    s.dispatch("set_value", resource="comfort", value=5)
    out.append(cur(s))
    s.undo()
    out.append(cur(s))
    s.redo()
    s.dispatch("adjust_value", resource="comfort", delta=2)
    out.append(cur(s))
    return tuple(out)


# comfort 3 of 10 (5 + 5 x level 1); set 5 -> 5; undo -> 3; redo (5) then +2 -> 7
S.case("comfort-edit", "decision 7: comfort 3 / 10 -> set 5 -> 5, undo -> 3, redo and +2 -> 7", (3, 10, 5, 3, 7))(_flow)


def _over():
    s = session()
    s.dispatch("set_value", resource="comfort", value=12)
    r = s.dispatch("adjust_value", resource="comfort", delta=-13)
    return cur(s), r.ok


# a manual set is never clamped (12 > max 10, over max shown); below 0 is refused: 12 - 13 = -1 -> refused, stays 12
S.case("comfort-over", "Over max: set 12 over the max 10 stays 12; -13 (below 0) refused", (12, False))(_over)

if __name__ == "__main__":
    sys.exit(S.run())
