"""Package 57 Part 4: how many catalog spells each class has, per circle (the class level field "levels" of the
spell catalog, e.g. "sorcerer/wizard 2, cleric/oracle 3, druid 2"). Prints a Markdown table; writes nothing.
    python Wp_claude/tools/spell_coverage.py
The catalog circle is the sorcerer / wizard level, else the lowest class level (Q390); here every class is counted at
ITS OWN level of the spell (the per-class levels stay in the card).
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPELLS = os.path.join(ROOT, "wp", "catalog", "data", "spells", "classic.json")
MAX = 9
SHOWN = ("sorcerer/wizard", "cleric/oracle", "druid", "paladin", "ranger", "bard", "inquisitor", "alchemist", "magus",
         "witch", "summoner/unchained summoner", "antipaladin", "bloodrager", "shaman", "psychic", "skald", "adept")


def levels(text):
    """{class name: level} of one spell ("sorcerer/wizard 2, cleric/oracle 3")."""
    out = {}
    for part in (text or "").split(","):
        m = re.match(r"^\s*(.+?)\s+(\d+)\s*$", part)
        if m:
            out[m.group(1).strip()] = int(m.group(2))
    return out


def table(entries):
    counts = {}
    for e in entries:
        for cls, lv in levels(e.get("levels")).items():
            counts.setdefault(cls, [0] * (MAX + 1))
            if 0 <= lv <= MAX:
                counts[cls][lv] += 1
    return counts


def own_circle(entries, cls):
    """How many spells of the class have the catalog circle equal to the class level (the rest: a lower circle
    of another class, Q390)."""
    same = other = 0
    for e in entries:
        lv = levels(e.get("levels")).get(cls)
        if lv is None:
            continue
        if lv == e.get("circle"):
            same += 1
        else:
            other += 1
    return same, other


def main():
    with io.open(SPELLS, encoding="utf-8") as f:
        entries = json.load(f)["entries"]
    counts = table(entries)
    head = "| class | " + " | ".join(str(i) for i in range(MAX + 1)) + " | total | catalog circle = class level |"
    print(head)
    print("|---" * (MAX + 4) + "|")
    rest = [c for c in sorted(counts) if c not in SHOWN]
    for cls in SHOWN + tuple(rest):
        row = counts.get(cls, [0] * (MAX + 1))
        same, other = own_circle(entries, cls)
        print("| %s | %s | %d | %d (other %d) |" % (cls, " | ".join(str(x) for x in row), sum(row), same, other))
    return 0


if __name__ == "__main__":
    sys.exit(main())
