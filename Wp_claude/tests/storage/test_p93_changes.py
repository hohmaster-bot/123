"""Package 93 A6.3: one entry changed twice (other fields each time): a file older than both changes gets both. Over the whole list of
wp/rules_data/entry_changes.json. Run: python Wp_claude/tests/storage/test_p93_changes.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.storage import entry_fill as ef  # noqa: E402

S = Suite("test_p93_changes")
with open(ef.PATH, encoding="utf-8") as F:
    DATA = json.load(F)


@S.case("both", "every field any version changed reaches the oldest file; the entries changed twice are there to see it", ([], True))
def _():
    lost, twice = [], 0
    for kind in ef.PARTS:
        got = ef._changes("2026.1.1", kind)
        for eid in {e for rows in DATA[kind].values() for e in rows}:
            fields = [set(rows[eid]) for rows in DATA[kind].values() if eid in rows]
            twice += len(fields) > 1
            if set().union(*fields) != set(got[eid]):
                lost.append((kind, eid))
    return lost, twice > 0


@S.case("between", "a file made between the two changes gets only the later one", (["divine"], ["caster", "divine", "mana_table"]))
def _():
    return tuple(sorted(ef._changes(app, "classes")["reindzher"]) for app in ("2026.12.26.4", "2026.12.26.2"))


if __name__ == "__main__":
    sys.exit(S.run())
