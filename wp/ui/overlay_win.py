"""The Windows part of the Lite mode (package 75 D): what tools/overlay_spike.py of packages 28 and 32 tried out, moved here
(the spike uses this module now): user32 with typed arguments, the global hotkeys, the click-through window, the picture of
the tray icon. Everything is skipped quietly where there is no Windows: the buttons and the tray menu do the same.

Hotkeys(api).set({action: "Ctrl+Alt+H"}) registers exactly these keys and returns the actions whose key is taken by another
program; .pressed(action) is a Qt signal. The keys belong to the thread, not to a window, so a rebuilt window keeps them.
Two actions of one key (a short action and a radial menu, package 79) are one key of the computer: pressed says the first
(the short one), sharing(action) all of them. probe(text) = could this key be registered now?"""
import sys

from PySide6.QtCore import QAbstractNativeEventFilter, QCoreApplication, QObject, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap

from wp.app.key_table import is_menu

WINDOWS = sys.platform == "win32"
WM_HOTKEY = 0x0312
MODS = {"Alt": 0x1, "Ctrl": 0x2, "Shift": 0x4, "Win": 0x8}
MOD_NOREPEAT = 0x4000
VK_F1 = 0x70
NAMED = {"Space": 0x20, "Tab": 0x09, "Esc": 0x1B, "Enter": 0x0D, "Home": 0x24, "End": 0x23, "PageUp": 0x21, "PageDown": 0x22,
         "Insert": 0x2D, "Delete": 0x2E, "Up": 0x26, "Down": 0x28, "Left": 0x25, "Right": 0x27, "Backspace": 0x08}
ALTGR, VK_SHIFT, KEYS, DOWN = (0x11, 0x12, 0xA2, 0xA5), 0x10, 256, 0x80     # Ctrl, Alt, left Ctrl, right Alt
ROOM, NO_TRACE = 8, 0x4                # signs of one key; ToUnicodeEx leaves the state of the keyboard alone (Windows 10)
GWL_EXSTYLE, WS_EX_LAYERED, WS_EX_TRANSPARENT = -20, 0x80000, 0x20
HWND_TOPMOST = -1
SWP_STAY = 0x1 | 0x2 | 0x10            # no resize, no move, no activation
FIRST_ID, PROBE_ID = 0x100, 0xBF00     # the ids of the hotkeys of this program
ESC_ID, VK_ESCAPE = 0xBF01, 0x1B       # Esc while a radial menu is open (it has no keyboard of its own)
MESSAGES = (b"windows_generic_MSG", b"windows_dispatcher_MSG")
ICON = 32                              # px, the picture of the tray icon
AIR, HALF = 2, 2
SHOWN, HIDDEN, THROUGH = "#3cb371", "#808080", "#ff9900"   # shown, folded or the other mode, the click-through corner


def user32():
    """user32 with typed arguments: a window handle is a pointer (64-bit); untyped ctypes overflows (package 32 fix)."""
    import ctypes
    from ctypes import wintypes
    u = ctypes.windll.user32
    if not getattr(u, "_wp_typed", False):
        u.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_uint, ctypes.c_uint]
        u.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
        u.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
        u.GetWindowLongW.restype = ctypes.c_long
        u.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
        u.SetWindowLongW.restype = ctypes.c_long
        u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int] * len(("x", "y", "w", "h")) + [
            ctypes.c_uint]
        u.GetKeyboardLayoutList.argtypes = [ctypes.c_int, ctypes.c_void_p]
        u.GetAsyncKeyState.argtypes = [ctypes.c_int]         # a key held for a radial menu (wp/ui/hold_keys.py)
        u.GetAsyncKeyState.restype = ctypes.c_short
        u.MapVirtualKeyExW.argtypes = [ctypes.c_uint, ctypes.c_uint, wintypes.HKL]
        u.ToUnicodeEx.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_char_p, wintypes.LPWSTR, ctypes.c_int, ctypes.c_uint,
                                  wintypes.HKL]
        u._wp_typed = True
    return u


def parse(text):
    """"Ctrl+Alt+H" -> (modifiers, virtual key); None when there is no key."""
    parts = [p for p in str(text or "").split("+") if p]
    if not parts:
        return None
    mods, key = 0, parts[-1]
    for m in parts[:-1]:
        mods |= MODS[m]
    if key in NAMED:
        return mods, NAMED[key]
    if len(key) > 1 and key[0] == "F" and key[1:].isdigit():
        return mods, VK_F1 + int(key[1:]) - 1
    return (mods, ord(key)) if len(key) == 1 else None


def plain(text):
    """A letter or a digit alone: as a global key it could not be typed in any other program."""
    return len(str(text or "")) == 1


def altgr(api, text):
    """The signs the player could not type any more: Ctrl+Alt is the same as AltGr, on the European layouts AltGr+2 is @, AltGr+7 a
    bracket (package 77). Asked from the keyboard layouts of this Windows; "" = the combination types nothing."""
    import ctypes
    got = parse(text)
    if got is None or got[0] & ~MODS["Shift"] != MODS["Ctrl"] | MODS["Alt"] or not hasattr(api, "ToUnicodeEx"):
        return ""
    n = api.GetKeyboardLayoutList(0, None)
    layouts, down, signs = (ctypes.c_void_p * n)(), bytearray(KEYS), []
    api.GetKeyboardLayoutList(n, layouts)
    for vk in ALTGR + (VK_SHIFT,) * bool(got[0] & MODS["Shift"]):
        down[vk] = DOWN
    for hkl in layouts:
        out = ctypes.create_unicode_buffer(ROOM)
        size = api.ToUnicodeEx(got[1], api.MapVirtualKeyExW(got[1], 0, hkl), bytes(down), out, ROOM, NO_TRACE, hkl)
        if size and out.value.isprintable() and out.value not in signs:
            signs.append(out.value)
    return " ".join(signs)


def set_through(widget, on):
    """The mouse goes to the window underneath (the style of the spike); False where it cannot be done."""
    if not WINDOWS:
        return False
    u, hwnd = user32(), int(widget.winId())
    style = u.GetWindowLongW(hwnd, GWL_EXSTYLE) | WS_EX_LAYERED
    u.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_TRANSPARENT if on else style & ~WS_EX_TRANSPARENT)
    return True


def lift(widget):
    """Over the Lite window: a dialog opened from it must not hide under its plates."""
    if WINDOWS:
        user32().SetWindowPos(int(widget.winId()), HWND_TOPMOST, 0, 0, 0, 0, SWP_STAY)


class _Filter(QAbstractNativeEventFilter):
    def __init__(self, owner):
        super().__init__()
        self.owner = owner

    def nativeEventFilter(self, event_type, message):
        if bytes(event_type) in MESSAGES:
            import ctypes.wintypes
            msg = ctypes.wintypes.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY and self.owner.fire(msg.wParam):
                return True, 0
        return False, 0


class Hotkeys(QObject):
    pressed = Signal(str)
    escape = Signal()

    def __init__(self, api=None):
        super().__init__()
        self.api = api if api is not None or not WINDOWS else user32()
        self.ids, self.keys, self.last, self.filter = {}, {}, FIRST_ID, None    # ids: {(mods, vk): hotkey id}

    def _register(self, hid, text):
        got = parse(text)
        return got is not None and self.api is not None and bool(
            self.api.RegisterHotKey(None, hid, got[0] | MOD_NOREPEAT, got[-1]))

    def set(self, wanted):
        """Exactly these keys from now on; returns the actions whose key could not be taken."""
        wanted = {a: k for a, k in wanted.items() if k}
        self._listen()
        needed = {parse(k) for k in wanted.values()}
        for got in [g for g in self.ids if g not in needed]:
            self.api.UnregisterHotKey(None, self.ids.pop(got))
        self.keys, taken, failed = {}, [], set()
        for action, key in wanted.items():
            got = parse(key)
            if got not in self.ids and got not in failed:
                self.last += 1
                if self._register(self.last, key):
                    self.ids[got] = self.last
                else:
                    failed.add(got)
            if got in self.ids:
                self.keys[action] = key
            else:
                taken.append(action)
        return tuple(taken)

    def probe(self, text):
        """Is the key free (or already ours)?"""
        if text in self.keys.values():
            return True
        ok = self._register(PROBE_ID, text)
        if ok:
            self.api.UnregisterHotKey(None, PROBE_ID)
        return ok

    def types(self, text):
        """The signs this combination types on the keyboard layouts of this Windows ("" = none)."""
        return altgr(self.api, text)

    def sharing(self, action):
        """Every registered action of the key of this one, the short ones first."""
        got = parse(self.keys.get(action))
        return tuple(sorted((a for a, k in self.keys.items() if parse(k) == got), key=is_menu)) if got else ()

    def watch_escape(self, on):
        """Esc of any program belongs to the open radial menu; given back when it closes."""
        if self.api is None:
            return
        if on:
            self._listen()
            self.api.RegisterHotKey(None, ESC_ID, MOD_NOREPEAT, VK_ESCAPE)
        else:
            self.api.UnregisterHotKey(None, ESC_ID)

    def _listen(self):
        if self.filter is None and self.api is not None and QCoreApplication.instance() is not None:
            self.filter = _Filter(self)
            QCoreApplication.instance().installNativeEventFilter(self.filter)

    def fire(self, hid):
        if hid == ESC_ID:
            self.escape.emit()
            return True
        got = next((g for g, i in self.ids.items() if i == hid), None)
        acts = sorted((a for a, k in self.keys.items() if parse(k) == got), key=is_menu) if got else []
        if not acts:
            return False
        self.pressed.emit(acts[0])
        return True

    def clear(self):
        self.set({})
        if self.filter is not None:
            QCoreApplication.instance().removeNativeEventFilter(self.filter)
            self.filter = None


def tray_pixmap(visible, click_through):
    """The tray icon: a green (shown) or grey (hidden) disc; an orange corner square when click-through is on."""
    pm = QPixmap(ICON, ICON)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setBrush(QColor(SHOWN if visible else HIDDEN))
    p.setPen(Qt.NoPen)
    p.drawEllipse(AIR, AIR, ICON - AIR - AIR, ICON - AIR - AIR)
    if click_through:
        p.setBrush(QColor(THROUGH))
        half = ICON // HALF
        p.drawRect(half, half, half, half)
    p.end()
    return pm
