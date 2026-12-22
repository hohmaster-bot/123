"""Package 77 C: the global keys of the Lite mode on a real Windows desktop, pressed in ANOTHER program. Not in run_all: it shows two
small windows, moves the mouse once and presses keys for some seconds.

Two processes: "program" = WipeFinder in the Lite mode on an empty temporary folder (every key it gets is written to a file); this one =
the other program: a window with a text field. The keys are pressed with SendInput (as a keyboard does it) and only while OUR field has the
focus of Windows. AltGr of the European layouts arrives as left Ctrl + right Alt: that is what "altgr" presses.
Run: python Wp_claude/tests/live/live_keys.py  -> one line per key: what the program got, what the text field got."""
import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)

LCTRL, RALT, LALT, SHIFT = 0xA2, 0xA5, 0xA4, 0xA0
UP, EXTENDED = 0x2, 0x1
CASES = [("Ctrl+Alt+1", (LCTRL, LALT), 0x31), ("Ctrl+Shift+1", (LCTRL, SHIFT), 0x31), ("Ctrl+Alt+H", (LCTRL, LALT), 0x48),
         ("AltGr+2 (@)", (LCTRL, RALT), 0x32), ("AltGr+7 ({)", (LCTRL, RALT), 0x37), ("AltGr+Q", (LCTRL, RALT), 0x51), ("2", (), 0x32)]


class KeyInput(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t)]


class MouseInput(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class Body(ctypes.Union):
    _fields_ = [("ki", KeyInput), ("mi", MouseInput)]


class Input(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", Body)]


def key(vk, up=False):
    scan = ctypes.windll.user32.MapVirtualKeyW(vk, 0)
    i = Input(1, Body(ki=KeyInput(vk, scan, (UP if up else 0) | (EXTENDED if vk == RALT else 0), 0, 0)))
    ctypes.windll.user32.SendInput(1, ctypes.byref(i), ctypes.sizeof(i))


def program(folder, out):
    """The other side: the program itself, in the Lite mode, with a character."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication
    from wp.app.session import Session
    from wp.ui import lite_mode
    from wp.ui.window import MainWindow
    app = QApplication([])
    win = MainWindow(Session(os.path.join(folder, "characters"), os.path.join(folder, "settings")))
    win.files.new_demo()
    mode = lite_mode.of(win)
    log = open(out, "a", encoding="utf-8", buffering=1)
    mode.hotkeys.pressed.connect(lambda a: log.write("key %s\n" % a))
    mode.start()
    mode.enter()
    log.write("ready %s\n" % sorted(mode.hotkeys.keys.values()))
    QTimer.singleShot(60000, app.quit)
    app.exec()


def main():
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QPlainTextEdit
    u = ctypes.windll.user32
    u.GetForegroundWindow.restype = ctypes.c_size_t
    folder = tempfile.mkdtemp(prefix="wp_live_")
    out = os.path.join(folder, "log.txt")
    child = subprocess.Popen([sys.executable, os.path.abspath(__file__), "program", folder, out])
    app = QApplication([])
    seen = []

    class Field(QPlainTextEdit):
        def keyPressEvent(self, e):
            seen.append((e.key(), e.text()))
            super().keyPressEvent(e)
    w = Field()
    w.setWindowTitle("WipeFinder: a check of the keys")
    w.setWindowFlag(Qt.WindowStaysOnTopHint)
    w.resize(420, 160)
    w.move(700, 420)

    def wait(s):
        end = time.time() + s
        while time.time() < end:
            app.processEvents()
            time.sleep(0.01)

    def read():
        return open(out, encoding="utf-8").read().splitlines() if os.path.exists(out) else []
    try:
        while not read() and child.poll() is None:
            wait(0.2)
        print(read()[0] if read() else "the program did not start")
        old = wintypes.POINT()
        u.GetCursorPos(ctypes.byref(old))
        w.show()
        w.raise_()
        w.activateWindow()
        wait(0.6)
        hwnd = int(w.winId())
        if u.GetForegroundWindow() != hwnd:            # Windows gives the focus only after a click
            p = w.mapToGlobal(w.rect().center())
            u.WindowFromPoint.restype = ctypes.c_size_t
            if u.GetAncestor(u.WindowFromPoint(wintypes.POINT(p.x(), p.y())), 2) in (hwnd, hwnd & 0xFFFFFFFF):
                u.SetCursorPos(p.x(), p.y())
                for flag in (0x2, 0x4):
                    i = Input(0, Body(mi=MouseInput(0, 0, 0, flag, 0, 0)))
                    u.SendInput(1, ctypes.byref(i), ctypes.sizeof(i))
                wait(0.6)
                u.SetCursorPos(old.x, old.y)
        for name, mods, vk in CASES:
            if u.GetForegroundWindow() != hwnd:
                print("%-14s not checked: the field has no focus" % name)
                continue
            n, m = len(read()), len(seen)
            for k in mods:
                key(k)
            key(vk)
            key(vk, True)
            for k in reversed(mods):
                key(k, True)
            wait(0.5)
            print("%-14s the program: %-22s the text field: %s" % (name, read()[n:] or "-", [x for x in seen[m:] if x[0] < 0x1000000] or "-"))
    finally:
        child.terminate()
        child.wait()
        w.close()
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    program(*sys.argv[2:4]) if sys.argv[1:2] == ["program"] else main()
