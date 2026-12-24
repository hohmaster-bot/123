"""Package 85, found by the real mouse: after a press the list of attacks jumped to its end. A pressed button that is
built anew handed the focus on to a button further down and the scroll area followed it. The list stays where it was
after a press in the strip of the start of a fight, in the list itself and on an action square.
Run: python Wp_claude/tests/ui/test_p85d.py"""
import os
import sys
import tempfile
from dataclasses import replace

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
    from PySide6.QtWidgets import QApplication, QPushButton, QScrollArea
except ImportError:
    print("test_p85d: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p85d")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p85d_")


def settle():
    for _ in range(8):
        QAPP.processEvents()


def run(s, command, **params):
    r = s.dispatch(command, **params)
    assert r.ok, (command, r.reason, r.params)


def take(s, kind, eid):
    run(s, "catalog_add", kind=kind, entry=ui_data.catalog_entry(s, kind, eid))


def window():
    s = Session(os.path.join(TMP, "characters"), os.path.join(TMP, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    s.new("Archer")
    take(s, "mechanics", "ranniag")
    take(s, "weapon_groups", "me_liquescit")
    take(s, "weapon_groups", "semper_eligit")
    ch = s.character
    s.character = replace(ch, weapons=tuple(replace(e, weapon=replace(e.weapon, grades=10)) for e in ch.weapons))
    take(s, "weapons", "me_knuckles")
    run(s, "equip_hands", iid=s.character.items[-1].iid)
    s.save()
    w.files.open_name("Archer")
    w.set_setting("hints_off", True)                    # the hint bubbles take room from the list
    w.resize(1920, 1010)
    w.show()
    w.activateWindow()
    QTest.qWaitForWindowActive(w, 2000)
    settle()
    return s, w


SES, WIN = window()


def lists():
    return [a for a in WIN.findChildren(QScrollArea)
            if a.objectName() == "list_area" and a.isVisible() and a.verticalScrollBar().maximum()]


def at(value=None):
    """Where the list of attacks stands; with a value: put it there first."""
    area = lists()[0]
    if value is not None:
        area.verticalScrollBar().setValue(value)
        settle()
    return area.verticalScrollBar().value()


def press(text):
    """A press as the mouse makes it: the button has the focus, then it is clicked."""
    b = [x for x in WIN.findChildren(QPushButton) if x.isVisible() and x.isEnabled() and x.text().startswith(text)][0]
    WIN.activateWindow()
    b.setFocus(Qt.MouseFocusReason)
    settle()
    assert QAPP.focusWidget() is b, "the button did not take the focus: the case would prove nothing"
    QTest.mouseClick(b, Qt.LeftButton)
    settle()
    QTest.qWait(50)
    settle()


def stance():
    press("\u041d\u0430\u0447\u0430\u0442\u044c \u0431\u043e\u0439")
    at(0)
    press("M\u0113 liquescit")
    return SES.character.active_stance, at()


def attack():
    at(0)
    press("\u041a\u0430\u0441\u0442\u0435\u0442\u044b")
    top = at()
    at(150)
    press("\u041a\u0430\u0441\u0442\u0435\u0442\u044b")
    return top, at()


def square():
    at(0)
    press("2")
    return at()


S.case("stance", "the stance from the start strip: taken, the list of attacks has not moved",
       ("me_liquescit.stance", 0))(stance)
S.case("attack", "a press of an attack in the list: at the top and in the middle the list stays", (0, 150))(attack)
S.case("square", "a press of an action square: the list stays", 0)(square)
sys.exit(S.run())
