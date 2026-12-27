"""Package 93 point 6.1: break entries that have grown old are found at once, without running them: the pattern of every
entry stands exactly once in its file (as tests/break_check.py will look for it), its broken text differs, and every suite
it names exists. Run: python Wp_claude/tests/test_break_fresh.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "core"))
from _runner import Suite  # noqa: E402
import break_check  # noqa: E402

S = Suite("test_break_fresh")
ENTRIES = break_check.registry()
FILES = {}


def found(entry):
    """How many times the pattern of the entry stands in its file, matched with the file's own line endings."""
    path = os.path.join(break_check.ROOT, entry["file"])
    if path not in FILES:
        FILES[path] = open(path, "rb").read() if os.path.isfile(path) else b""
    raw = FILES[path]
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    return raw.count(entry["old"].encode("utf-8").replace(b"\n", nl))


@S.case("pattern", "every break entry finds its pattern exactly once", [])
def _():
    return [(e["id"], found(e)) for e in ENTRIES if found(e) != 1]


@S.case("suites", "every break entry names suites that exist, and changes something", ([], []))
def _():
    gone = [(e["id"], s) for e in ENTRIES for s in e["suites"] if not os.path.isfile(os.path.join(HERE, s))]
    return gone, [e["id"] for e in ENTRIES if e["old"] == e["new"]]


if __name__ == "__main__":
    sys.exit(S.run())
