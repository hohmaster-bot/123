"""Package 40 P1 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 7. The
resources block of the default profile has a comfort row (data: wp/ui/data/resources.json order); a click opens the
value editor; "+2" / "5" / the -1 / +1 buttons are adjust_value / set_value on comfort. Numbers by hand: the demo
character (level 2: comfort max 5 + 5 x 2 = 15), comfort set to 3 first. The shot resources_dark.png is made by
ui/test_resources.py (the block changed: one more row).
Run: python Wp_claude/tests/ui/test_p40a.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p40a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.ui import app as ua  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p40a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p40a_")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    ua.start_character(w)
    s.dispatch("set_value", resource="comfort", value=3)
    w.character_changed()
    QAPP.processEvents()
    return s, w, w.blocks["resources"]


def cur(s):
    return s.view("resources")["comfort"]["current"]


def _row():
    s, w, b = started("row")
    row = b.rows["comfort"]
    return row.label.text(), row.value.text(), sorted(row.button_widgets)


S.case("comfort-row", "decision 7: the comfort row in the default profile: label, 3 / 10 (max 10, package 61), -1 / +1",
       ("Comfort", "3 / 10", ["minus", "plus"]))(_row)


def _editor():
    s, w, b = started("editor")
    dlg = b.open_editor("comfort")
    dlg.value.setText("+2")
    dlg.accept()
    out = [cur(s)]
    b.apply_edit("comfort", "8")
    out.append(cur(s))
    b.press("comfort", "plus")
    out.append(cur(s))
    cmds = [e.command for e in s.character.log[-3:]]
    s.undo()
    out.append(cur(s))
    return out, cmds, dlg.temp is None


# 3 + 2 = 5 (adjust_value); "8" = set_value 8; +1 -> 9; undo -> 8
S.case("comfort-editor", "decision 7: a click opens the editor: +2 -> 5, set 8 -> 8, +1 -> 9, undo -> 8; no temp field",
       ([5, 8, 9, 8], ["adjust_value", "set_value", "adjust_value"], True))(_editor)

if __name__ == "__main__":
    sys.exit(S.run())
