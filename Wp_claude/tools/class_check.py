"""Class self-review helper (package 48, ARCH/class_playbook.md step "Self-review").

Lists every ability of a class from the shipped catalog (wp/catalog/data/class_abilities/*.json): its level, group /
option, the mechanics it carries (effects, pools, numbers, statuses, usage, triggers, rerolls, choice), the numbers
found in its text, and how many test / break files name its id. A line is marked
  CHECK  when the text has a number (a digit or a number word) and the ability carries no mechanics,
  NOTEST when it carries mechanics but no test file names its id.
The marks are hints for the hand review, not errors: the battlefield text stays text (the playbook rule of thumb).

Run: python Wp_claude/tools/class_check.py <class id> [--text]   (--text also prints the ability text)
     python Wp_claude/tools/class_check.py --list                   (the class ids)
"""
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.path.join(ROOT, "wp", "catalog", "data", "class_abilities")
TESTS = os.path.join(ROOT, "Wp_claude", "tests")
# number words of the owner texts (escaped: code files are ASCII only)
WORDS = ("\u0443\u0434\u0432\u043e\u0435\u043d", "\u043f\u043e\u043b\u043e\u0432\u0438\u043d",
         "\u0443\u0440\u043e\u0432\u043d", "\u0440\u0430\u0432\u043d")
MECH = ("effects", "pools", "numbers", "statuses", "usage", "triggers", "rerolls", "choice")


def abilities():
    out = []
    for path in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        with io.open(path, encoding="utf-8") as f:
            data = json.load(f)
        out += data.get("entries", data) if isinstance(data, dict) else data
    return out


def test_texts():
    out = []
    for path in glob.glob(os.path.join(TESTS, "**", "*.py"), recursive=True):
        with io.open(path, encoding="utf-8", errors="replace") as f:
            out.append(f.read())
    return out


def mechanics(a):
    parts = []
    for e in a.get("effects", ()):
        parts.append("effect %s=%s%s" % (e.get("target"), e.get("value"), (" " + e["btype"]) if e.get("btype") else ""))
    for p in a.get("pools", ()):
        parts.append("pool %s max %s (%s)" % (p.get("id"), p.get("max"), p.get("restore", "manual")))
    for n in a.get("numbers", ()):
        parts.append("number %s = %s" % (n.get("id"), n.get("formula")))
    for s in a.get("statuses", ()):
        parts.append("status %s (%s)" % (s.get("id"), s.get("duration", "infinite")))
    if a.get("usage"):
        parts.append("usage %s" % (a["usage"],))
    for t in a.get("triggers", ()):
        parts.append("trigger %s" % (t.get("event"),))
    if a.get("rerolls"):
        parts.append("rerolls %d" % len(a["rerolls"]))
    if a.get("choice"):
        parts.append("choice %s" % a["choice"])
    return parts


def numbers_in(text):
    low = text.lower()
    return re.findall(r"[+-]?\d+", text) + [w for w in WORDS if w in low]


def report(cid, show_text=False, out=sys.stdout):
    tests = test_texts()
    rows = [a for a in abilities() if a.get("class") == cid]
    marks = {"CHECK": 0, "NOTEST": 0}
    for a in sorted(rows, key=lambda r: (r.get("level", 0), r.get("group", ""), r["id"])):
        mech = mechanics(a)
        nums = numbers_in(a.get("text", ""))
        tested = sum(1 for t in tests if a["id"] in t)
        mark = "CHECK " if nums and not mech else ("NOTEST" if mech and not tested else "      ")
        if mark.strip():
            marks[mark.strip()] += 1
        out.write("%s L%d %-28s %s | %s\n" % (mark, a.get("level", 0), a["id"], a.get("option") or a.get("group", ""),
                                              a.get("name", "")))
        for m in mech:
            out.write("         - %s\n" % m)
        if nums:
            out.write("         text numbers: %s; tests naming it: %d\n" % (", ".join(nums), tested))
        if show_text:
            out.write("         text: %s\n" % a.get("text", "").replace("\n", " "))
    out.write("%s: abilities %d, CHECK %d, NOTEST %d\n" % (cid, len(rows), marks["CHECK"], marks["NOTEST"]))
    return marks


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not argv or argv[0] == "--list":
        print(" ".join(sorted({a.get("class", "") for a in abilities()})))
        return 0
    report(argv[0], "--text" in argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
