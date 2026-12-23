"""Package 81 part C through the window (owner 2026-12-23, RULES/buffs.md "Stacks"): the row 1 ... 9 in the menu of a
status, the number on its box (sheet and Lite), "take one off" in combat, the line of the damage window.
Run: python Wp_claude/tests/ui/test_p81c.py"""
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
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QWidgetAction
except ImportError:
    print("test_p81c (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import damage_window  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p81c_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p81cui_")
ENTRY = next(e for e in cs.load_shipped("statuses").entries if e["id"] == "vulnerability")
V = "\u0423\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u044c"


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag, combat=False):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(hp_rolls=(8,), balance_current=20, reactions=1))
    s.save()
    w.files.open_name("Hero")
    w.resize(1440, 900)
    w.show()
    s.dispatch("add_status", status=convert.status_from_entry(ENTRY), active=True)
    if combat:
        s.dispatch("start_combat")
    settle()
    return s, w


def box(block):
    return next(b for b in block.boxes if b.it.what == "status")


def click(menu, n):
    QTest.mouseClick(menu.stacks[n - 1], Qt.LeftButton)
    settle()


def _row():
    s, w = hero("row")
    m = box(w.blocks["statuses"]).menu()
    first = m.actions()[0]
    look = (isinstance(first, QWidgetAction), [b.text() for b in m.stacks] == list("123456789"),
            [b.text() for b in m.stacks if b.isChecked()], min(min(b.width(), b.height()) for b in m.stacks) >= 24)
    m.popup(w.pos())
    settle()
    click(m, 3)
    after = (m.isVisible(), s.character.statuses[0].stacks, box(w.blocks["statuses"]).words)
    lit = [b.text() for b in box(w.blocks["statuses"]).menu().stacks if b.isChecked()]
    w.close()
    return look, after, lit


S.case("row", "the first row of the menu: nine buttons side by side, the present number lit; one click sets it and "
       "closes the menu; the box says x3", ((True, True, ["1"], True), (False, 3, V + " \u00d73"), ["3"]))(_row)


def _lite():
    s, w = hero("lite")
    s.dispatch("set_status_stacks", sid=s.character.statuses[0].sid, stacks=2)
    m = lite_mode.of(w)
    m.enter()
    settle()
    block = m.lite.plates["statuses"].block
    b = box(block)
    words, menu = b.words, b.menu()
    click(menu, 4)
    words4 = box(block).words
    m.leave()
    w.close()
    return words, words4


S.case("lite", "Lite: the same number on the box and the same row in the menu", (V + " \u00d72", V + " \u00d74"))(_lite)


def _shed():
    s, w = hero("shed", combat=True)
    s.dispatch("set_status_stacks", sid=s.character.statuses[0].sid, stacks=2)
    settle()
    b = box(w.blocks["statuses"])
    acts = b.menu().acts
    text = acts["shed"].text()
    acts["shed"].trigger()
    settle()
    one = (s.character.statuses[0].stacks, s.character.actions_current, box(w.blocks["statuses"]).words)
    w.close()
    s2, w2 = hero("calm")
    calm = "shed" in box(w2.blocks["statuses"]).menu().acts
    w2.close()
    return text, one, calm


S.case("shed", "in combat the menu takes one off for 1 action; out of combat it is not offered",
       ("\u0421\u043d\u044f\u0442\u044c \u043e\u0434\u043d\u0443 (1 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435)",
        (1, 2, V), False))(_shed)


def _damage():
    s, w = hero("damage")
    s.dispatch("set_status_stacks", sid=s.character.statuses[0].sid, stacks=2)
    d = damage_window.open_damage(w, 999)
    d.amount.setText("1")
    settle()
    lines = d.total.text().split("\n")
    d.close()
    w.close()
    return "\u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u044c +4" in lines


S.case("damage-line", "the damage window shows the addition as its own line", True)(_damage)

if __name__ == "__main__":
    sys.exit(S.run())
