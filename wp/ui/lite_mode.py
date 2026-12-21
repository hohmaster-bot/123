"""Which of the two modes is on (D20; package 75 D): the full window or Lite, never both; the global keys. The tray icon:
wp/ui/lite_tray.py.

of(win) = the one LiteMode of a main window. enter() hides the main window and shows wp/ui/lite_window.py, leave() the other
way; fold(), through() (the mouse goes through the plates), page(id), exit(): the same things from a key, the tray menu, the
buttons of Lite and the menu "View". While Lite is on the main window sleeps: its blocks are not refreshed, they catch up on
the way back.
Global keys (wp/ui/overlay_win.py): switch the modes and exit always; fold and click-through while Lite is on; the pages only
while it is unfolded, so folded Lite gives F2 back to the browser. A key taken by another program is named in the message
line and in the settings; the buttons and the tray do the same without it. Each time Lite starts it takes clicks.
Nothing here touches the character."""
from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QWidget

from wp.app import lite_data as ls
from wp.ui import components as cp
from wp.ui import overlay_win as ow
from wp.ui.lite_tray import Tray

TOGGLE = "toggle_mode"
LITE = "lite"
STATE = {"fold": ls.FOLD, "through": ls.THROUGH, "exit": ls.EXIT}


def of(win):
    if win.lite_mode is None:
        win.lite_mode = LiteMode(win)
    return win.lite_mode


class NoKeys:
    """Tests (a quiet window) take no key of the computer."""

    def RegisterHotKey(self, *_args):
        return True

    def UnregisterHotKey(self, *_args):
        return True


class LiteMode(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.on, self.folded, self.passing, self.lite, self.taken = win, False, False, False, None, ()
        self.paused = False
        self.hotkeys = ow.Hotkeys(NoKeys() if win.quiet else None)
        self.hotkeys.pressed.connect(self.hotkey)
        self.tray = Tray(self)

    # ------------------------------------------------------------ start and stop
    def start(self):
        """The program starts: the tray icon and the keys; True = it starts in Lite (the setting default_mode)."""
        self.tray.start()
        self.win.session.subscribe(self.on_topics)
        QApplication.instance().aboutToQuit.connect(self.stop)
        if self.win.session.setting("default_mode") == LITE and self.win.session.character is not None:
            return self.enter()
        self.sync()
        return False

    def stop(self):
        self.hotkeys.clear()
        self.tray.stop()

    def on_topics(self, _topics):
        """The keys, the language or the editor mode changed while the full window is on (Lite tells itself)."""
        if not self.on and not self.win.gone:
            self.sync()

    # ------------------------------------------------------------ the two modes
    def enter(self):
        """Lite instead of the full window."""
        win = self.win
        if self.on:
            return True
        if win.session.character is None:
            win.message(win.tr("reason.no_character"))
            return False
        QGuiApplication.setQuitOnLastWindowClosed(False)
        self.on, self.folded, self.passing = True, False, False
        win.sleep()
        if self.lite is None:
            from wp.ui.lite_window import LiteWindow
            self.lite = LiteWindow(self)
        self.lite.say("")
        self.lite.apply_look()
        self.lite.show()
        QApplication.instance().installEventFilter(self)
        self.sync()
        return True

    def leave(self):
        """The full window instead of Lite."""
        if not self.on:
            return False
        self._mouse(False)
        self.on = False
        QApplication.instance().removeEventFilter(self)
        self.lite.hide()
        if self.win.gone:                  # the program is closing
            return False
        self.win.wake()
        QGuiApplication.setQuitOnLastWindowClosed(True)
        self.raise_full()
        self.sync()
        return True

    def toggle(self):
        return self.leave() if self.on else self.enter()

    def raise_full(self):
        w = self.win
        w.setWindowState(w.windowState() & ~Qt.WindowMinimized)
        w.show()
        w.raise_()
        w.activateWindow()
        return True

    # ------------------------------------------------------------ what Lite does
    def fold(self, on=None):
        """The pill instead of the plates and back."""
        if not self.on:
            return False
        self.folded = not self.folded if on is None else bool(on)
        self.lite.refresh_all()
        self.sync()
        return True

    def way_back(self):
        """Is there a way to take clicks again: the key or the icon at the clock."""
        return ls.THROUGH in self.hotkeys.keys or self.tray.icon is not None

    def _mouse(self, passing):
        """Only a real Windows window has the style (the tests draw into memory)."""
        self.passing = passing
        if QGuiApplication.platformName() == "windows":
            ow.set_through(self.lite, passing)

    def through(self, on=None):
        """The mouse goes through the plates to the program underneath, and back."""
        if not self.on:
            return False
        on = not self.passing if on is None else bool(on)
        if on and not self.way_back():
            self.lite.say(self.win.tr("lite.no_way_back"), cp.WARNING)
            return False
        self._mouse(on)
        self.lite.say(self.win.tr("lite.through_on", hotkey=self.hotkeys.keys.get(ls.THROUGH, "-")) if on else "", cp.WARNING)
        self.sync()
        return True

    def page(self, pid):
        return self.on and not self.folded and self.lite.show_page(pid)

    def settings(self):
        """The section "Lite" of the settings."""
        from wp.ui.page_window import open_page
        shown = open_page(self.win, "settings")
        shown.page.open_section(LITE)
        return shown

    def editor(self):
        return self.win.session.set_editor_mode(not self.win.session.editor_mode)

    def exit(self):
        """The whole program, with the question about changes that are not saved."""
        if not self.win.close():
            return False
        self.on = False
        if self.lite is not None:
            self.lite.hide()
        self.stop()
        if not self.win.quiet:
            QApplication.instance().quit()
        return True

    def act(self, key):
        """A line of the tray menu."""
        got = getattr(self, {"full": "leave", LITE: "enter"}.get(key, key))()
        self.tray.show_state()             # a line that changed nothing keeps its tick
        return got

    # ------------------------------------------------------------ the keys
    def wanted(self):
        """{action: key} that must work now."""
        out = {TOGGLE: self.win.session.setting("hotkeys").get(TOGGLE, "")}
        for key, what in ls.own_keys(self.win.session.profile(LITE)):
            if what == ls.EXIT or self.on and (not what.startswith(ls.PAGE) or not self.folded):
                out[what] = key
        return out

    def pause(self, on):
        """A key is being typed in the settings: the global keys wait."""
        self.paused = bool(on)
        return self.sync()

    def sync(self):
        """The keys and the icon of the state of now; a key that another program holds is named once."""
        wanted = {} if self.paused else self.wanted()
        taken = self.hotkeys.set(wanted)
        if taken != self.taken and not self.paused:
            self.taken = taken
            if taken:
                self.warn(", ".join("%s (%s)" % (wanted[a], self.name_of(a)) for a in taken))
        self.tray.show_state()

    def warn(self, keys):
        text = self.win.tr("lite.taken", keys=keys)
        self.win.messages.append(text)
        return self.lite.say(text, cp.WARNING) if self.on else self.win.status(text)

    def name_of(self, action):
        tr = self.win.tr
        if action.startswith(ls.PAGE):
            p = next((p for p in self.win.session.profile(LITE)["pages"] if ls.PAGE + p["id"] == action), None)
            return tr("tab." + p["kind"]) if p else action
        return tr("lite.key." + action)

    def key_of(self, act):
        """The key that does the same as a line of the menu; "" = none (or taken by another program)."""
        return self.hotkeys.keys.get(TOGGLE if act == ("full" if self.on else LITE) else STATE.get(act, ""), "")

    def name(self, act):
        return self.win.tr("lite.act." + ("unfold" if act == "fold" and self.folded else act))

    def tip(self, act):
        """The hover of a button of Lite: what it does and its key."""
        key = self.key_of(act)
        return "%s (%s)" % (self.name(act), key) if key else self.name(act)

    def hotkey(self, action):
        if action.startswith(ls.PAGE):
            return self.page(action[len(ls.PAGE):])
        return {TOGGLE: self.toggle, ls.FOLD: self.fold, ls.THROUGH: self.through, ls.EXIT: self.exit}[action]()

    def eventFilter(self, obj, event):
        """A window opened from Lite stands over its plates."""
        if event.type() == QEvent.Show and isinstance(obj, QWidget) and obj.isWindow() and obj is not self.lite \
                and obj.windowType() in (Qt.Dialog, Qt.Window) and not self.win.quiet:
            QTimer.singleShot(0, obj, lambda: ow.lift(obj) if obj.isVisible() else None)
        return False
