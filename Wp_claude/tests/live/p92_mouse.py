"""Package 92: the five heroes of walkthrough/p92_five.py with the REAL mouse and keyboard of Windows on visible windows: every
QTest.mouseClick becomes a move of the cursor and a press at the middle of the control, every key a key of the system.
Run (nobody touches the mouse): python Wp_claude/tests/live/p92_mouse.py [hero ...]. ASCII only."""
import ctypes
import os
import sys
import time

os.environ["QT_QPA_PLATFORM"] = "offscreen" if "--quiet" in sys.argv else "windows"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "walkthrough"))
import p82_creation as p82  # noqa: E402
import p92_five as five  # noqa: E402
from PySide6.QtCore import QEvent, QObject, QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMenu  # noqa: E402

U = ctypes.windll.user32
DOWN, UP, KEY_UP, CTRL = 2, 4, 2, 0x11
TOPMOST, NO_MOVE_SIZE = -1, 0x43
COUNT = {"clicks": 0, "keys": 0, "lost": 0}


class Seen(QObject):
    """Did the press arrive at a window of the program?"""
    got = 0

    def eventFilter(self, obj, event):
        if event.type() == QEvent.MouseButtonPress and event.spontaneous():
            self.got += 1
        return False


SEEN = Seen()


def wait(seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        QApplication.processEvents()
        time.sleep(0.005)


def click(widget, button=Qt.LeftButton, _modifier=Qt.NoModifier, pos=None, **_k):
    top = widget.window()
    if not isinstance(widget, QMenu):          # a menu stands where it was opened; raising a window would close it
        if not top.isVisible() or not top.property("p92"):       # a quiet program builds its windows without showing them
            top.setProperty("p92", True)
            top.show()
            top.move(10, 32)
            wait(0.4)
        U.SetWindowPos(ctypes.c_void_p(int(top.winId())), ctypes.c_void_p(TOPMOST), 0, 0, 0, 0, NO_MOVE_SIZE)
        top.raise_()
        top.activateWindow()
    wait(0.08)
    pos = pos or QPoint(widget.width() // 2, widget.height() // 2)       # only now: the window has its size
    at = widget.mapToGlobal(pos) * top.devicePixelRatioF()
    for _try in range(2):
        before = SEEN.got
        U.SetCursorPos(int(at.x()), int(at.y()))
        wait(0.05)
        over = QApplication.widgetAt(widget.mapToGlobal(pos))
        if over is not widget and not (over is not None and widget.isAncestorOf(over)):
            five.FOUND.append(("covered", type(widget).__name__, ascii(getattr(widget, "text", str)())[:60], type(over).__name__))
        U.mouse_event(DOWN, 0, 0, 0, 0)
        U.mouse_event(UP, 0, 0, 0, 0)
        wait(0.12)
        if SEEN.got > before:
            COUNT["clicks"] += 1
            return
        COUNT["lost"] += 1
    five.FOUND.append(("the press did not arrive", type(widget).__name__))


def key(widget, code, modifier=Qt.NoModifier, *_a, **_k):
    vk = int(code)                         # letters: the code of Qt is the code of Windows
    if modifier == Qt.ControlModifier:
        U.keybd_event(CTRL, 0, 0, 0)
    U.keybd_event(vk, 0, 0, 0)
    U.keybd_event(vk, 0, KEY_UP, 0)
    if modifier == Qt.ControlModifier:
        U.keybd_event(CTRL, 0, KEY_UP, 0)
    COUNT["keys"] += 1
    wait(0.05)


class Hands:
    mouseClick = staticmethod(click)
    keyClick = staticmethod(key)
    qWait = staticmethod(QTest.qWait)


def main(names):
    app = QApplication.instance()
    app.installEventFilter(SEEN)
    p82.QTest = five.QTest = Hands
    if names:
        five.HEROES = tuple(h for h in five.HEROES if h["name"] in names)
    real = os._exit

    def told(code):
        print(COUNT)
        sys.stdout.flush()
        real(code)
    five.os._exit = told
    five.main()


if __name__ == "__main__":
    main(sys.argv[1:])
