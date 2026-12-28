"""Package 77 C: the global keys of the Lite mode on a real Windows desktop, pressed in ANOTHER program. Not in run_all: it shows two
small windows, moves the mouse once and presses keys for some seconds.

Two processes: "program" = WipeFinder in the Lite mode on an empty temporary folder (every key it gets is written to a file); this one =
the other program: a window with a text field. The keys are pressed with SendInput (as a keyboard does it) and only while OUR field has the
focus of Windows. AltGr of the European layouts arrives as left Ctrl + right Alt: that is what "altgr" presses.
Package 79: the radial menus too. F1 / F2 are HELD while the other program has the focus: our text field, then a browser
(Edge with an empty temporary profile showing a page that writes every key it gets into its title). The program writes every
change of the open menu and of the page of Lite; the foreground window is read while the menu is open.

Run: python Wp_claude/tests/live/live_keys.py  -> one line per key: what the program got, what the other program got."""
import ctypes
import os
import shutil
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)

LCTRL, RALT, LALT, SHIFT = 0xA2, 0xA5, 0xA4, 0xA0
UP, EXTENDED = 0x2, 0x1
F1, F2 = 0x70, 0x71
MARK = "WPKEY%d" % os.getpid()          # the title of the page in the browser (of this run only)
PAGE = ("<title>%s</title><body><textarea autofocus style='width:90%%;height:90vh'></textarea><script>"
        "addEventListener('keydown',function(e){document.title+=' '+e.key;e.preventDefault()},true)</script>" % MARK)
EDGE = [os.path.join(os.environ.get(k, ""), "Microsoft", "Edge", "Application", "msedge.exe")
        for k in ("ProgramFiles(x86)", "ProgramFiles")]
AWAY = 150                              # px of the screen the mouse goes from the middle of a wheel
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
    last = []

    def watch():
        m = getattr(win, "radial", None)
        state = "menu=%s page=%s" % (m.menu_record["id"] if m else "-", mode.lite.page()["id"])
        if last[-1:] != [state]:
            last.append(state)
            log.write(state + "\n")
    timer = QTimer()
    timer.timeout.connect(watch)
    timer.start(20)
    QTimer.singleShot(90000, app.quit)
    app.exec()


def click(u, x, y, back):
    """A left click at a point of the screen (Windows gives the focus only after a click), then the mouse goes back."""
    u.SetCursorPos(x, y)
    for flag in (0x2, 0x4):
        i = Input(0, Body(mi=MouseInput(0, 0, 0, flag, 0, 0)))
        u.SendInput(1, ctypes.byref(i), ctypes.sizeof(i))
    u.SetCursorPos(back.x, back.y)


def title(u, hwnd):
    text = ctypes.create_unicode_buffer(400)
    u.GetWindowTextW(ctypes.c_size_t(hwnd), text, 400)
    return text.value


def find(u, start):
    """The top window whose title starts with `start` (0: none)."""
    found = []
    proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def each(h, _l):
        if u.IsWindowVisible(h) and title(u, h or 0).startswith(start):
            found.append(h)
        return True
    u.EnumWindows(proc(each), 0)
    return found[0] if found else 0


def menus(u, hwnd, read, wait, at, got):
    """Hold and tap F1 / F2 while the window `hwnd` has the focus; got() = what that program was given meanwhile."""
    def run(name, vk, move, hold):
        if u.GetForegroundWindow() != hwnd:
            print("%-34s not checked: the other program has no focus" % name)
            return
        n = len(read())
        u.SetCursorPos(*at)
        kept = None
        key(vk)
        try:
            wait(hold)
            if move:
                u.SetCursorPos(at[0] + move[0], at[1] + move[1])
                wait(0.3)
            kept = u.GetForegroundWindow() == hwnd
        finally:
            key(vk, True)
        wait(0.6)
        states = [x for x in read()[n:] if x.startswith("menu=")]
        print("%-34s focus kept: %-3s the program: %s | the other program got: %s"
              % (name, "yes" if kept else "NO", " -> ".join(states) or "no change", got() or "-"))

    # the wheel of the pages: combat at the top, skills at 120 degrees (right, low), doll at 240
    run("hold F1, point at Skills, release", F1, (int(AWAY * 0.866), int(AWAY * 0.5)), 0.6)
    run("tap F2 (the Combat page)", F2, None, 0.05)
    run("hold F2, release in the middle", F2, None, 0.6)
    run("hold F1, point at the Doll, release", F1, (-int(AWAY * 0.866), int(AWAY * 0.5)), 0.6)


def close_browser(u, hwnd, proc):
    """Edge hands its window to another process and the one we started ends: the window says which process to stop."""
    pid = wintypes.DWORD(proc.pid)
    if hwnd:
        u.GetWindowThreadProcessId(ctypes.c_size_t(hwnd), ctypes.byref(pid))
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid.value)], capture_output=True)


def browser(u, folder, read, wait, old):
    """The same over a browser of its own (nothing of the owner's browser is touched)."""
    edge = next((p for p in EDGE if os.path.isfile(p)), None)
    if edge is None:
        print("browser: not checked, Edge is not found")
        return
    page = os.path.join(folder, "page.html")
    with open(page, "w", encoding="ascii") as f:
        f.write(PAGE)
    proc = subprocess.Popen([edge, "--user-data-dir=" + os.path.join(folder, "edge"), "--no-first-run",
                             "--no-default-browser-check", "--window-position=400,200", "--window-size=1000,700",
                             "--app=file:///" + page.replace("\\", "/")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    hwnd = 0
    try:
        end = time.time() + 20
        while not hwnd and time.time() < end:
            wait(0.3)
            hwnd = find(u, MARK)
        if not hwnd:
            print("browser: not checked, its window did not appear")
            return
        wait(1.0)
        r = wintypes.RECT()
        u.GetWindowRect(ctypes.c_size_t(hwnd), ctypes.byref(r))
        at = ((r.left + r.right) // 2, (r.top + r.bottom) // 2)
        if u.GetForegroundWindow() != hwnd:
            u.WindowFromPoint.restype = ctypes.c_size_t
            if u.GetAncestor(u.WindowFromPoint(wintypes.POINT(*at)), 2) == hwnd:
                click(u, at[0], at[1], old)
                wait(0.6)
        print("browser (Edge), title of its page: %s" % title(u, hwnd))
        menus(u, hwnd, read, wait, at, lambda: title(u, hwnd)[len(MARK):].strip())
    finally:
        close_browser(u, hwnd, proc)
        wait(2.0)                      # it lets go of its temporary profile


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

    def focus_field():
        w.show()
        w.raise_()
        w.activateWindow()
        wait(0.6)
        hwnd = int(w.winId())
        if u.GetForegroundWindow() != hwnd:            # Windows gives the focus only after a click
            p = w.mapToGlobal(w.rect().center())
            u.WindowFromPoint.restype = ctypes.c_size_t
            if u.GetAncestor(u.WindowFromPoint(wintypes.POINT(p.x(), p.y())), 2) in (hwnd, hwnd & 0xFFFFFFFF):
                click(u, p.x(), p.y(), old)
                wait(0.6)

    try:
        while not read() and child.poll() is None:
            wait(0.2)
        print(read()[0] if read() else "the program did not start")
        old = wintypes.POINT()
        u.GetCursorPos(ctypes.byref(old))
        focus_field()
        hwnd = int(w.winId())
        print("--- radial menus over our text field")
        r = wintypes.RECT()
        u.GetWindowRect(ctypes.c_size_t(hwnd), ctypes.byref(r))
        had = [len(seen)]

        def field():
            new, had[0] = seen[had[0]:], len(seen)
            return [hex(k) for k, _text in new]
        menus(u, hwnd, read, wait, ((r.left + r.right) // 2, (r.top + r.bottom) // 2), field)
        print("--- radial menus over a browser")
        w.hide()
        browser(u, folder, read, wait, old)
        u.SetCursorPos(old.x, old.y)
        focus_field()
        print("--- keys (the last ones fold the Lite mode and end the program)")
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
            print("%-14s the program: %-22s the text field: %s" % (name, [x for x in read()[n:] if x.startswith("key ")] or "-",
                                                             [x for x in seen[m:] if x[0] < 0x1000000] or "-"))
    finally:
        child.terminate()
        child.wait()
        w.close()
        shutil.rmtree(folder, ignore_errors=True)        # the temporary profile of the browser too


if __name__ == "__main__":
    program(*sys.argv[2:4]) if sys.argv[1:2] == ["program"] else main()
