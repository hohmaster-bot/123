"""Package 74 C through the WINDOW (owner 2026-12-21, Q504, RULES/resources.md): DR 5/bludgeoning does not work on a bludgeoning
part and takes 5 off a slashing one; a hit without a type has no DR; the damage window says before the hit which DR worked
or was ignored and why. Run: python Wp_claude/tests/ui/test_p74c.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p74c: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model.character import Feat  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p74c")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p74c_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
BLUNT, SLASH = u"\u0434\u0440\u043e\u0431\u044f\u0449\u0435\u0435", "slashing"


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.resize(1440, 900)
    w.show()
    s.dispatch("edit_sheet", hp_current=20, balance_current=20)
    s.dispatch("set_value", resource="mana", value=0)
    s.dispatch("add_entry", collection="feats", record=Feat("skin", "Skin", effects=(Effect("dr", 5, note=BLUNT),)))
    settle()
    return s, w


def hit(tag, dtype):
    """(HP after 12 of this type, the line of the part before the hit)."""
    s, w = hero(tag)
    dlg = w.blocks["resources"].open_damage(((12, dtype),))
    dlg.show()
    settle()
    line = dlg.lines[0].text()
    if dtype == "bludgeoning":
        dlg.grab().save(os.path.join(SHOTS, "dr_bypass_dark.png"))
    dlg.apply_button.click()
    settle()
    left = s.character.hp_current
    w.close()
    return left, line


@S.case("types", "Q504: DR 5/bludgeoning: 12 bludgeoning -> HP 20 - 12 = 8 and the line says why the DR does not work; 12 "
        "slashing -> 20 - 7 = 13 and the line names the DR", (8, True, 13, True))
def _():
    a, why = hit("blunt", "bludgeoning")
    b, how = hit("slash", SLASH)
    word = u"\u043d\u0435 \u0434\u0435\u0439\u0441\u0442\u0432\u0443\u0435\u0442"      # "does not work"
    return a, "5/" + BLUNT in why and word in why, b, "5/" + BLUNT in how and word not in how


@S.case("simple", "Q504: the simple hit of 12 has no type: no DR, 20 - 12 = 8", 8)
def _():
    s, w = hero("simple")
    w.blocks["combat"].buttons["take_damage"].click()
    dlg = w.blocks["resources"].dialog
    dlg.show()
    settle()
    QTest.keyClicks(dlg.amount, "12")
    QTest.keyClick(dlg.amount, Qt.Key_Return)
    settle()
    left = s.character.hp_current
    w.close()
    return left


sys.exit(S.run())
