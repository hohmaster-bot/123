"""Package 65, stage 0 (UI/DESIGN_SYSTEM.md section 15): the inventory of the interface (UI/inventory.json, made by
tools/make_ui_inventory.py) knows EVERY control of the program. A fresh sweep of the live window and of the code
(tools/ui_sweep.py, about 40 s) is compared with it (tools/check_ui_inventory.py): a new button, window, question, form
or command without an inventory entry fails. Without PySide6 the sweep is SKIPPED.
Run: python Wp_claude/tests/ui/test_p65a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in (os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "..", "tools"), ROOT):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

S = Suite("test_p65a")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    import PySide6  # noqa: F401
    QT = True
except ImportError:
    QT = False

if QT:
    import check_ui_inventory as check  # noqa: E402
    import make_ui_inventory as inv  # noqa: E402
    import ui_sweep  # noqa: E402

    RULES, SAVED = inv.load_rules(), check.load()

    @S.case("sweep-in-inventory", "package 65 B: every control, window, question, form and command a fresh sweep finds is "
            "in UI/inventory.json and has a place rule; every window class was opened; no error on the way",
            ([], [], [], [], True))
    def _():
        found = ui_sweep.sweep()
        got = check.compare(found, SAVED, RULES)
        return got["missing"], got["bare"], found["missed"], found["errors"], len(found["controls"]) >= 500

    @S.case("inventory-complete", "package 65 B: each entry has a label or a kind, a known frequency and a known target; "
            "an entry without a home is marked by an open question in its remark", ([], []))
    def _():
        bad = [c["id"] for c in SAVED["controls"] if c["frequency"] not in RULES["frequencies"]
               or c["target"] not in RULES["targets"] or not (c["label"] or c["kind"])]
        homeless = [c["id"] for c in SAVED["controls"] if not c["target"] and not any(
            q in c["note"] for q in RULES["questions"])]
        return bad, homeless

    @S.case("missing-is-found", "the checker names a control the inventory does not have (a made-up one)",
            ["block:ac_block/Made.up", "command:made_up"])
    def _():
        found = {"controls": {"block:ac_block/Made.up": {}}, "commands": {"made_up": ()}}
        return check.compare(found, SAVED, RULES)["missing"]
else:
    S.case("skipped", "PySide6 is not installed: the sweep is SKIPPED", True)(lambda: True)

if __name__ == "__main__":
    sys.exit(S.run())
