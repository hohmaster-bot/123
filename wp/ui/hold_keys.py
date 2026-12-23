"""A key held or pressed for a moment (package 79 B): the short action of the key and its radial menu. NO keyboard hook:
Windows gives the press (RegisterHotKey), and only while the key is held a timer asks GetAsyncKeyState of exactly this key
until it is up; nothing is polled when no key is held. In the full window the same from the key events of Qt.

Holder(api, clock).press(vk, short, menu): short = what a press does (or None), menu = a callable that opens the menu and
returns it (or None when there is nothing to open). Held hold_ms = the menu; up earlier = the short action; a key with only a
menu opens it at once, and if it is up within stay_ms without a choice the menu stays open for a click. The menu answers
lit() (is an item pointed at), release() (do it, or nothing), stay(), cancel(); it calls done() when it closes by itself.
The times: wp/settings/data/radial_menus.json.

FullKeys(win): the keys of the menus while the full window is on; a text field keeps its keys."""
import time

from PySide6.QtCore import QEvent, QObject, QTimer
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QComboBox, QKeySequenceEdit, QLineEdit, QPlainTextEdit,
                               QTextEdit)

from wp.app import key_table as kt
from wp.app import radial_data as rm

DOWN = 0x8000                          # GetAsyncKeyState: the key is down now
MS = 1000.0
TYPING = (QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox, QKeySequenceEdit)
KEY_EVENTS = (QEvent.ShortcutOverride, QEvent.KeyPress, QEvent.KeyRelease)


class Holder(QObject):
    def __init__(self, api, clock=time.monotonic):
        """api: a callable -> the object with GetAsyncKeyState (the tests change it), or None."""
        super().__init__()
        self.api, self.clock = api, clock
        self.timer = QTimer(self)
        self.timer.setInterval(rm.TIMES["poll_ms"])
        self.timer.timeout.connect(self.tick)
        self.shown = self.short = self.make = self.held = None
        self.since = 0.0

    def polled(self, vk):
        """A callable "is the key still down?" of the computer, None where it cannot be asked."""
        api = self.api()
        if not hasattr(api, "GetAsyncKeyState"):
            return None
        return lambda: bool(api.GetAsyncKeyState(vk) & DOWN)

    @property
    def busy(self):
        """A key is being held and watched."""
        return self.held is not None

    def press(self, vk, short, menu, down=None):
        """The key went down. down: "is it still down?" (the full window knows it from its events)."""
        if self.busy:                  # two fast presses between two looks: the first one is over
            self._up()
        self.drop()
        if menu is None:
            return None if short is None else short()
        down = down or self.polled(vk)
        if down is None or not down():                     # up already (or nothing to ask): a short press
            if short is not None:
                return short()
            self.shown = menu()
            return None if self.shown is None else self.shown.stay()
        self.short, self.make, self.held, self.since = short, menu, down, self.clock()
        if short is None:
            self._open()
        if self.held is not None:
            self.timer.start()
        return None

    def _open(self):
        self.shown = self.make()
        if self.shown is None:         # nothing to open: the release does nothing
            self._forget()

    def _forget(self):
        self.timer.stop()
        self.short = self.make = self.held = None

    def tick(self):
        if self.held is None:
            return self.timer.stop()
        if not self.held():
            return self._up()
        if self.shown is None and (self.clock() - self.since) * MS >= rm.TIMES["hold_ms"]:
            self._open()
        return None

    def _up(self):
        short, shown, ms = self.short, self.shown, (self.clock() - self.since) * MS
        only_menu = short is None
        self._forget()
        if shown is None:
            if ms >= rm.TIMES["hold_ms"]:      # held long enough, the timer had not looked yet: nothing was chosen
                return None
            return None if short is None else short()
        if only_menu and ms <= rm.TIMES["stay_ms"] and not shown.lit():
            return shown.stay()
        self.shown = None
        return shown.release()

    def done(self, menu):
        """The menu closed by itself (a click, Esc): the key, still down perhaps, does nothing more."""
        if menu is self.shown:
            self.shown = None
            self._forget()

    def drop(self):
        """Lite folded or left, another press: the open menu goes, nothing happens."""
        shown, self.shown = self.shown, None
        self._forget()
        if shown is not None:
            shown.cancel()


def key_text(event):
    """A key event in the words of the settings ("Ctrl+Alt+H"); "" for a modifier alone."""
    from wp.ui.key_edit import to_text
    return to_text(QKeySequence(event.keyCombination()))


class FullKeys(QObject):
    """The menus of the full window: a key with a menu is taken before the shortcuts of the window see it."""

    def __init__(self, win):
        super().__init__(win)
        self.win, self.down_key = win, None
        QApplication.instance().installEventFilter(self)

    def found(self, event):
        """(the short action or None, the id of the menu) of this key; None when the key has no menu."""
        session = self.win.session
        text = key_text(event)
        if not text:
            return None
        same = [a for a in kt.actions(session) if kt.norm(kt.key_of(session, a) or "-") == kt.norm(text)]
        mid = next((a[len(kt.MENU):] for a in same if kt.is_menu(a) and not kt.empty_menu(session, a)), None)
        if mid is None:
            return None
        return (self.sheet if kt.SHEET in same else None), mid

    def sheet(self):
        return self.win.actions["character_sheet"].trigger()

    def ours(self, obj):
        """The event of a widget of a window of the full program, Lite off, no text being typed."""
        mode = self.win.lite_mode
        if (mode is not None and mode.on) or not obj.isWidgetType():
            return False
        top = obj.window()      # a key a field lets pass climbs to its parents: the field that has the focus counts
        for x in (obj, QApplication.focusWidget(), top.focusWidget()):
            if isinstance(x, TYPING) or (isinstance(x, QComboBox) and x.isEditable()):
                return False
        return top is self.win or top in self.win.page_windows.values()

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.ApplicationDeactivate and self.down_key is not None:
            self.down_key = None
            self.holder().drop()
        if kind not in KEY_EVENTS or self.win.gone or not self.ours(obj):
            return False
        if kind == QEvent.KeyRelease:
            if self.down_key is None or event.isAutoRepeat() or event.key() != self.down_key:
                return False
            self.down_key = None
            self.holder().tick()
            return True
        got = self.found(event)
        if got is None:
            return False
        if kind == QEvent.ShortcutOverride:            # the key comes as a press, not as the shortcut
            event.accept()
            return True
        if event.isAutoRepeat() or self.down_key is not None:
            return True
        self.press(event.key(), *got)
        return True

    def holder(self):
        from wp.ui import lite_mode
        return lite_mode.of(self.win).holder

    def press(self, key, short, mid):
        from wp.ui import radial_window
        self.down_key = key
        self.holder().press(0, short, lambda: radial_window.open_menu(self.win, mid), down=lambda: self.down_key == key)
