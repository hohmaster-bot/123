"""Package 75 D: Lite for the tests (test_p75e, test_p75f): the keys go to a list instead of Windows (Keys), the free area of
the screen is 1366 x 728."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))

from _p74_kit import SHOTS, hero, settle  # noqa: E402

from PySide6.QtCore import QPoint, QPointF, QRect, Qt  # noqa: E402
from PySide6.QtGui import QColor, QMouseEvent, QPainter, QPixmap  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.i18n import i18n  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui import overlay_win as ow  # noqa: E402

SCREEN = (1366, 728)


def ru(key, **p):
    return i18n.t(key, "ru", **p)


class Keys:
    """The keys of the computer: held = taken by another program."""

    def __init__(self, held=()):
        self.held, self.now = {ow.parse(k) for k in held}, {}

    def RegisterHotKey(self, _hwnd, hid, mods, vk):
        got = (mods & ~ow.MOD_NOREPEAT, vk)
        if got in self.held or got in self.now.values():
            return False
        self.now[hid] = got
        return True

    def UnregisterHotKey(self, _hwnd, hid):
        return self.now.pop(hid, None) is not None


def lite(tag, screen=SCREEN, held=(), enter=True, **kw):
    s, w, _p = hero(tag, size=(1366, 768), **kw)
    m = lite_mode.of(w)
    m.hotkeys = ow.Hotkeys(Keys(held))
    m.hotkeys.pressed.connect(m.hotkey)
    if enter:
        w.actions["lite"].trigger()
        m.lite.fixed = QRect(0, 0, *screen)
        m.lite.place()
        settle()
        m.lite.place()
    return s, w, m


def press_key(m, text):
    """The key arrives from Windows (WM_HOTKEY)."""
    hid = next((i for i, got in m.hotkeys.api.now.items() if got == ow.parse(text)), None)
    done = hid is not None and m.hotkeys.fire(hid)
    settle()
    return done


def click(w, button=Qt.LeftButton, at=None):
    QTest.mouseClick(w, button, Qt.NoModifier, at or w.rect().center())
    settle()


def shot(lt, name):
    """Lite over a map: a dark and a light half."""
    pm = QPixmap(lt.size())
    pm.fill(QColor("#4f6b4a"))
    p = QPainter(pm)
    p.fillRect(pm.width() // 2, 0, pm.width(), pm.height(), QColor("#e6dfcf"))
    p.drawPixmap(0, 0, lt.grab())
    p.end()
    pm.save(os.path.join(SHOTS, name + ".png"))


def hp(s):
    return s.view("resources")["hp"]["current"]


def drag(handle, dx, dy):
    a = handle.mapToGlobal(QPoint(5, 5))
    for kind, at, held in ((QMouseEvent.MouseButtonPress, a, Qt.LeftButton), (QMouseEvent.MouseMove, a + QPoint(dx, dy), Qt.LeftButton),
                           (QMouseEvent.MouseButtonRelease, a + QPoint(dx, dy), Qt.NoButton)):
        e = QMouseEvent(kind, QPointF(5, 5), QPointF(at), Qt.LeftButton, held, Qt.NoModifier)
        {QMouseEvent.MouseButtonPress: handle.mousePressEvent, QMouseEvent.MouseMove: handle.mouseMoveEvent,
         QMouseEvent.MouseButtonRelease: handle.mouseReleaseEvent}[kind](e)
    settle()
