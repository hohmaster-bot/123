"""Package 94: UI/SCREEN_PLACES.md, the table "old place -> new place" of every control of the former main screen, from
UI/inventory.json and UI/screen_places.json. `rows()` is used by the test. ASCII only."""
import json
import re
from pathlib import Path

UI = Path(__file__).resolve().parents[1] / "UI"
AREA = "block:"


def load(name):
    with open(UI / name, encoding="utf-8") as f:
        return json.load(f)


def rows():
    """((id, label, place or None, probe), ...) of every control of a block of the main window."""
    rules = [(re.compile(p), place, probe) for p, place, probe in load("screen_places.json")["rules"]]
    out = []
    for c in load("inventory.json")["controls"]:
        if c["area"].startswith(AREA):
            hit = next(((place, probe) for p, place, probe in rules if p.search(c["id"])), (None, ""))
            out.append((c["id"], c["label"], c["area"][len(AREA):]) + hit)
    return tuple(out)


def main():
    names, lines, last = load("inventory_rules.json")["blocks"], [], None
    texts = load("screen_places.json")["texts"]
    lines += [texts["title"], "", texts["intro"], ""]
    for _cid, label, block, place, _probe in rows():
        if block != last:
            lines += ["", "## " + names.get(block, block), "", texts["head"], "|---|---|"]
            last = block
        lines.append("| %s | %s |" % (str(label).replace("|", "/"), place))
    with open(UI / "SCREEN_PLACES.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("SCREEN_PLACES.md: %d controls" % len(rows()))


if __name__ == "__main__":
    main()
