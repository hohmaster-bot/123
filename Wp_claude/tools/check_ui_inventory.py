"""Package 65: does UI/inventory.json know every control of the window?

A fresh sweep (ui_sweep.py) against the saved inventory. A control, a command or a window that the inventory does not
have = failure (run make_ui_inventory.py and give it a place in UI/inventory_rules.json). An inventory entry the sweep
no longer finds is only named: the window may hide it for this character.

python Wp_claude/tools/check_ui_inventory.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_ui_inventory as inv  # noqa: E402


def load():
    with open(inv.JSON, encoding="utf-8") as f:
        return json.load(f)


def compare(found, saved, rules):
    """{"missing": controls / commands absent from the inventory, "stale": entries not seen, "bare": no rule}."""
    have = {c["id"] for c in saved["controls"]}
    cmds = {c["id"] for c in saved["commands"]}
    return {"missing": sorted(set(found["controls"]) - have)
            + ["command:" + c for c in sorted(set(found["commands"]) - cmds)],
            "stale": sorted(have - set(found["controls"])) + ["command:" + c for c in sorted(
                cmds - set(found["commands"]))],
            "bare": [i for i in sorted(found["controls"]) if inv.place(rules, i) is None]
            + ["command:" + c for c in sorted(found["commands"]) if inv.place_command(rules, c) is None]}


def main():
    import ui_sweep
    found = ui_sweep.sweep()
    got = compare(found, load(), inv.load_rules())
    for key in ("missing", "stale", "bare"):
        for cid in got[key]:
            print("%s: %s" % (key, cid.encode("ascii", "backslashreplace").decode()))
    bad = bool(got["missing"] or got["bare"] or found["missed"] or found["errors"])
    print("inventory check: controls %d, missing %d, without a place rule %d, not seen now %d, windows never opened %s"
          % (len(found["controls"]), len(got["missing"]), len(got["bare"]), len(got["stale"]), found["missed"]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
