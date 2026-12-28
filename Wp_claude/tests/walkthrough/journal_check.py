"""Package 64 (owner 2026-12-15, Q448): the journal lines of the FULL walkthrough in Russian.
Runs the window walkthrough of run_walkthrough.py (the package 62 scenario a-d and the old sections 0-10; the real
window, offscreen, Russian) WITHOUT writing WALKTHROUGH_62.md (the screenshots go to a temp folder), renders every
journal line written on the way (wp/app/journal_text.py, Russian) and reports the lines that have a Latin word
outside the allowlist: spell names (the spells of the character, Q445), Roman numerals of the catalog skill names
(III), and the words the driver typed itself (proper names / free text in the params name, title, text, note, value, brand, sub, and the
record names the line keeps). Prints a summary; exit 1 when a line has a Latin word outside the allowlist.
Not in run_all (a discovery run, a few minutes; the run_all test is model/test_pkg64a.py "p2-no-latin").
Run: python Wp_claude/tests/walkthrough/journal_check.py"""
import os
import re
import sys
import tempfile

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import wt_kit as k  # noqa: E402

k.SHOTS = tempfile.mkdtemp(prefix="wp_jc_shots_")
import run_walkthrough as rw  # noqa: E402
from wp.app import journal_text as jt  # noqa: E402
from wp.commands import journal  # noqa: E402

LATIN = re.compile(r"[A-Za-z][A-Za-z']+")
ROMAN = re.compile(r"^[IVX]+$")
TYPED = ("name", "title", "text", "note", "value", "brand", "sub")
LINES = []
_record = journal.record


def record(before, result, command, params):
    r = _record(before, result, command, params)
    e = r.entry
    allowed = set()
    for key, v in dict(e.params).items():
        if key in TYPED and isinstance(v, str):
            allowed.update(LATIN.findall(v))
        if isinstance(v, dict) and isinstance(v.get("name"), str):    # a catalog record: its own name
            allowed.update(LATIN.findall(v["name"]))
    for v in dict(e.names).values():
        allowed.update(LATIN.findall(str(v)))
    for sp in getattr(r.state, "spells", ()):
        allowed.update(LATIN.findall(sp.name))
    LINES.append((e.command, jt.line(e, "ru"), allowed))
    return r


def main():
    journal.record = record
    try:
        rw.wt_62c.run_all()
    except Exception as ex:  # noqa: BLE001 - a crash of a part is a finding, the lines so far still count
        print("scenario a-d stopped: %s" % ex)
    try:
        rw.run()
    except Exception as ex:  # noqa: BLE001
        print("sections 0-10 stopped: %s" % ex)
    bad = []
    for cmd, text, allowed in LINES:
        words = [w for w in LATIN.findall(text) if w not in allowed and not ROMAN.match(w)]
        if words:
            bad.append((cmd, words))
    cmds = sorted(set(c for c, _t, _a in LINES))
    print("journal lines: %d, commands: %d, lines with a Latin word outside the allowlist: %d" % (
        len(LINES), len(cmds), len(bad)))
    for cmd, words in sorted(set((c, tuple(w)) for c, w in bad)):
        print("  %s: %s" % (cmd, ", ".join(words)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
