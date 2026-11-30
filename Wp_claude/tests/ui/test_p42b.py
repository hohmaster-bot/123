"""Package 42 P2 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the Skills tab has Edit in
the editor mode only (the skill form: ranks by hand); the sheet form renames the character (decision 3): the window
title shows the name and the file name; undo brings the file name back.
Run: python Wp_claude/tests/ui/test_p42b.py"""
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
    print("test_p42b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.core.skills import Skill  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p42b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p42b_")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(skills=(Skill("acrobatics", "dex", ranks=2),)))
    w.character_changed()
    w.show()
    QAPP.processEvents()
    return s, w


def _skill():
    s, w = started("skill")
    w.blocks["tabs"].select("skills")
    p = w.blocks["combat"].pages["skills"]
    QAPP.processEvents()
    hidden = p.buttons["edit_record"].isVisible()
    w.actions["editor"].trigger()
    QAPP.processEvents()
    shown = p.buttons["edit_record"].isVisible()
    p.select(0)
    d = p.press("edit_record")
    d.set_text("ranks", "4")
    ok = d.save()
    QAPP.processEvents()
    out = hidden, shown, ok, p.table.item(0, 2).text(), p.table.item(0, 3).text()
    w.close()
    return out


# Dex 10 -> mod 0: ranks 4 -> bonus +4
S.case("skill", "Skills: Edit only in the editor mode; ranks 2 -> 4 in the form -> the row shows 4 and +4",
       (False, True, True, "4", "+4"))(_skill)


def _name():
    s, w = started("name")
    w.actions["editor"].trigger()
    before = w.windowTitle()
    d = open_form(w, "sheet")
    d.set_text("name", "Hilda")
    d.save()
    QAPP.processEvents()
    after = w.windowTitle()
    s.undo()
    QAPP.processEvents()
    out = "Hero" in before, "Hilda" in after and "Hero" in after, s.name, "Hilda" not in w.windowTitle()
    w.close()
    return out


S.case("name", "decision 3: the sheet form renames the character: the title shows Hilda (Hero), the file stays Hero; "
       "undo -> the title without Hilda", (True, True, "Hero", True))(_name)

if __name__ == "__main__":
    sys.exit(S.run())
