"""Package 74, part B through the WINDOW: a click on the HP number or its flask changes HP; the box "no OT for it".
Expected values by hand from the package text and RULES/resources.md (a hit without a type, nothing reduces it).
Run: python Wp_claude/tests/ui/test_p74b.py"""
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
    print("test_p74b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model.character import Feat  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p74b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p74b_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def hero(tag, balance=20):
    """Klementin: HP 20, the given balance, no mana (it would absorb a hit), DR 5 (it must not touch a plain change)."""
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.resize(1440, 900)
    w.show()
    s.dispatch("edit_sheet", hp_current=20, balance_current=balance)
    s.dispatch("set_value", resource="mana", value=0)
    s.dispatch("add_entry", collection="feats", record=Feat("hide", "Hide", effects=(Effect("dr", 5),)))
    QAPP.processEvents()
    return s, w, w.blocks["resources"]


def state(s):
    v = s.view("resources")
    return tuple(v[k]["current"] for k in ("hp", "balance")) + (v["ot"], v["pain"])


def typed(b, text, plain=True, temp=""):
    """The dialog of the last click filled in and accepted."""
    dlg = b.dialog
    dlg.value.setText(text)
    dlg.temp.setText(temp)
    dlg.plain.setChecked(plain)
    dlg.accept()
    QAPP.processEvents()


def records(s):
    return len(s.character.log)


@S.case("open", "B: a click on the HP number and on the flask opens the same field; the box is ticked at first; the name of "
        "the box is the owner's", (True, True, True, u"\u041d\u0435 \u043d\u0430\u0447\u0438\u0441\u043b\u044f\u0442\u044c \u041e\u0422"))
def _():
    s, w, b = hero("open")
    row = b.rows["hp"]
    QTest.mouseClick(row.value, Qt.LeftButton)
    first = b.dialog
    b.dialog = None
    QTest.mouseClick(row.tube, Qt.LeftButton)
    return type(first).__name__ == "EditPopup", type(b.dialog).__name__ == "EditPopup", first.plain.isChecked(), \
        first.plain.text()


@S.case("sources", "the maximum keeps its sources: the right button on the HP number; other numbers by a click as before",
        ("hp_max", "mana_max"))
def _():
    s, w, b = hero("sources")
    QTest.mouseClick(b.rows["hp"].value, Qt.RightButton)
    a = w.sources.number
    QTest.mouseClick(b.rows["mana"].value, Qt.LeftButton)
    return a, w.sources.number


@S.case("plain", "B, the box ticked: -7 -> 13, 5 -> 5, +4 -> 9; balance 20, OT and pain stay; each is ONE record and one undo",
        ([13, 5, 9], True, [1, 1, 1], 5))
def _():
    s, w, b = hero("plain")
    before = state(s)
    hp, n = [], []
    for text in ("-7", "5", "+4"):
        k = records(s)
        QTest.mouseClick(b.rows["hp"].value, Qt.LeftButton)
        typed(b, text)
        hp.append(state(s)[0])
        n.append(records(s) - k)
    same = state(s)[1:] == before[1:]
    s.undo()
    return hp, same, n, state(s)[0]


def _hit(tag, n, balance):
    """The simple hit without a type of the damage window."""
    s, w, b = hero(tag, balance)
    dlg = b.press("hp", "take_damage")
    dlg.show()
    QTest.keyClicks(dlg.amount, str(n))
    QTest.keyClick(dlg.amount, Qt.Key_Return)
    dlg.close()
    return state(s)


@S.case("hit", "B, the box not ticked: -7 with balance 3 = the simple hit of 7 without a type: HP 13 (DR 5 does "
        "not work on a part without a type), balance 0, the 4 above it: OT +4, pain +1; one record, one undo",
        (True, 13, 0, 4, 1, 1, "take_hit", True))
def _():
    s, w, b = hero("hit", 3)
    before, k = state(s), records(s)
    QTest.mouseClick(b.rows["hp"].tube, Qt.LeftButton)
    typed(b, "-7", plain=False)
    got = state(s)
    n, command = records(s) - k, s.character.log[-1].command
    s.undo()
    return got == _hit("same", 7, 3), got[0], got[1], got[2] - before[2], got[3] - before[3], n, command, state(s) == before


@S.case("set_lower", "B: a lower number set with the box not ticked = a loss of the difference: 20 -> 13 is the hit of 7; a higher "
        "number is always a plain change", (True, 25, True))
def _():
    s, w, b = hero("lower", 3)
    QTest.mouseClick(b.rows["hp"].value, Qt.LeftButton)
    typed(b, "13", plain=False)
    same = state(s) == _hit("same2", 7, 3)
    before = state(s)
    QTest.mouseClick(b.rows["hp"].value, Qt.LeftButton)
    typed(b, "25", plain=False)
    return same, state(s)[0], state(s)[1:] == before[1:]


@S.case("temp", "the temporary HP field stays: 6 -> temporary HP 6, HP 20", (6, 20))
def _():
    s, w, b = hero("temp")
    QTest.mouseClick(b.rows["hp"].tube, Qt.LeftButton)
    b.dialog.grab().save(os.path.join(SHOTS, "hp_click_dark.png"))
    typed(b, "", temp="6")
    return s.view("resources")["temp_hp"], state(s)[0]


sys.exit(S.run())
