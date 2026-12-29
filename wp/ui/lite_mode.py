"""Which of the two modes is on (D20; package 75 D): the full window or Lite, never both; the global keys. The tray icon:
wp/ui/lite_tray.py.

of(win) = the one LiteMode of a main window. enter() hides the main window and shows wp/ui/lite_window.py, leave() the other
way; fold(), through() (the mouse goes through the plates), page(id), exit(): the same things from a key, the tray menu, the
buttons of Lite and the menu "View". While Lite is on the main window sleeps: its blocks are not refreshed, they catch up on
the way back.
Global keys (wp/ui/overlay_win.py; which ones work now: wp/app/key_table.py wanted): switch the modes and exit always; fold and
click-through while Lite is on; its pages and the cells of the quick access panel only while it is unfolded, so folded Lite gives
F2 back to the browser. A key taken by another program is named in the message line and in the settings; the buttons and the tray
do the same without it. Each time Lite starts it takes clicks.
Nothing here touches the character."""
from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QWidget

from wp.app import key_table as kt
from wp.ui import components as cp
from wp.ui import hold_keys
from wp.ui import lite_pick
from wp.ui import overlay_win as ow
from wp.ui.lite_tray import Tray

LITE = "lite"
LOOK = 3                               # taken keys named one by one, more of them as a number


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
        self.paused, self.asked = False, {}
        self.hotkeys = ow.Hotkeys(NoKeys() if win.quiet else None)
        self.hotkeys.pressed.connect(self.hotkey)
        self.holder = hold_keys.Holder(lambda: self.hotkeys.api)      # package 79: a held key = its menu
        self.tray = Tray(self)
        lite_pick.tell_keys(win)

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
        """The keys, the language or the editor mode changed while the full window is on (Lite tells itself); in Lite only
        a change of the keys that must work (package 80: the page of the spells comes with the first spell)."""
        if not self.win.gone and (not self.on or not self.paused and self.wanted() != self.asked):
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
        self.lite = lite_pick.window(self)
        self.lite.begin()
        self.lite.say(win.tr("lite.corner.news") if lite_pick.news(win) else "")
        self.lite.apply_look()
        self.lite.show()
        QApplication.instance().installEventFilter(self)
        self.sync()
        return True

    def leave(self):
        """The full window instead of Lite."""
        if not self.on:
            return False
        self.drop_wheel()
        self._mouse(False)
        self.on = False
        QApplication.instance().removeEventFilter(self)
        self.lite.end()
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
        self.drop_wheel()
        self.lite.refresh_all()
        self.sync()
        return True

    def way_back(self):
        """Is there a way to take clicks again: the key or the icon at the clock."""
        return kt.THROUGH in self.hotkeys.keys or self.tray.icon is not None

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
        self.lite.show_passing()
        self.lite.say(self.win.tr("lite.through_on", hotkey=self.hotkeys.keys.get(kt.THROUGH, "-")) if on else "", cp.WARNING)
        self.sync()
        return True

    def relook(self):
        """The setting "which Lite" changed while Lite is on: the other window comes."""
        lite_pick.tell_keys(self.win)
        if self.on and lite_pick.shown(self.win) != self.lite.look:
            self.drop_wheel()
            old, fixed = self.lite, self.lite.fixed
            self.lite = lite_pick.window(self)
            if self.lite is not old:
                self.lite.begin()
                self.lite.fixed = fixed
                self.lite.show()
                self._mouse(self.passing)              # a new window of Windows knows nothing of the clicks through
            self.lite.apply_look()
            self.sync()

    def rest(self):
        """The window "Everything else" of the parts at the corners."""
        return self.on and not self.folded and self.lite.look != lite_pick.PANELS and self.lite.open_rest()

    def drop_wheel(self):
        """An open wheel goes, also one that was opened by a press on its name."""
        self.holder.drop()
        if getattr(self.win, "radial", None) is not None:
            self.win.radial.cancel()

    def open_wheel(self, mid):
        """A press on the name of a wheel: it stays open for a click."""
        menu = self.menu(mid)
        return None if menu is None else menu.stay()

    def page(self, pid):
        return self.on and not self.folded and self.lite.show_page(pid)

    def cell(self, action):
        """The key of a cell of the quick access panel."""
        if not self.on or self.folded:
            return None
        return self.lite.press_cell(kt.index_of(self.win.session, action))

    def settings(self, section=LITE):
        """The section "Lite" of the settings."""
        from wp.ui.page_window import open_page
        shown = open_page(self.win, "settings")
        shown.page.open_section(section)
        return shown

    def editor_pages(self):
        """The editor of the pages (package 76)."""
        from wp.ui.lite_pages import open_pages
        return open_pages(self.win, self.lite.page()["id"] if self.lite is not None else "")

    pages = editor_pages                   # a line of the tray menu

    def menus(self):
        """The radial menus in the settings (package 79)."""
        return self.settings("quick")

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
        return kt.wanted(self.win.session, self.on, self.folded)

    def pause(self, on):
        """A key is being typed in the settings: the global keys wait."""
        self.paused = bool(on)
        return self.sync()

    def sync(self):
        """The keys and the icon of the state of now; a key that another program holds is named once."""
        lite_pick.tell_keys(self.win)
        wanted = self.asked = {} if self.paused else self.wanted()
        taken = self.hotkeys.set(wanted)
        if taken != self.taken and not self.paused:
            self.taken = taken
            if taken:
                names = ["%s (%s)" % (wanted[a], self.name_of(a)) for a in taken[:LOOK]]
                more = [self.win.tr("keys.more", n=len(taken) - LOOK)] if len(taken) > LOOK else []
                self.warn(", ".join(names + more))
        self.tray.show_state()
        self.win.creatures.sync_lite()         # package 89A A3

    def warn(self, keys):
        text = self.win.tr("lite.taken", keys=keys)
        self.win.messages.append(text)
        return self.lite.say(text, cp.WARNING) if self.on else self.win.status(text)

    def name_of(self, action):
        return kt.name(self.win.session, self.win.tr, action)

    def key_of(self, act):
        """The key that does the same as a line of the menu; "" = none (or taken by another program)."""
        return self.hotkeys.keys.get(kt.TOGGLE if act == ("full" if self.on else LITE) else act, "")

    def name(self, act):
        return self.win.tr("lite.act." + ("unfold" if act == "fold" and self.folded else act))

    def tip(self, act):
        """The hover of a button of Lite: what it does and its key."""
        key = self.key_of(act)
        return "%s (%s)" % (self.name(act), key) if key else self.name(act)

    def hotkey(self, action):
        """A key of the computer: its action at once; a key with a radial menu is watched while held."""
        acts = self.hotkeys.sharing(action) or (action,)
        mid = next((a[len(kt.MENU):] for a in acts if kt.is_menu(a)), None)
        short = None if kt.is_menu(acts[0]) else acts[0]
        if mid is None:
            return self.do(action)
        got = ow.parse(self.hotkeys.keys.get(action))
        return self.holder.press(got[-1] if got else 0, None if short is None else lambda: self.do(short),
                                 lambda: self.menu(mid))

    def menu(self, mid):
        """The radial menu round the mouse; None when there is nothing to open."""
        from wp.ui import radial_window
        if self.on and self.folded:
            return None
        return radial_window.open_menu(self.win, mid)

    def do(self, action):
        if action.startswith(kt.PAGE):
            return self.page(action[len(kt.PAGE):])
        if action.startswith(kt.CELL):
            return self.cell(action)
        return {kt.TOGGLE: self.toggle, kt.FOLD: self.fold, kt.THROUGH: self.through, kt.EXIT: self.exit, kt.REST: self.rest}[action]()

    def _lift(self, window):
        """Over the plates and with the keyboard: the key came from another program."""
        if window.isVisible():
            ow.lift(window)
            window.activateWindow()

    def eventFilter(self, obj, event):
        """A window opened from Lite stands over its plates."""
        if event.type() == QEvent.Show and isinstance(obj, QWidget) and obj.isWindow() and obj is not self.lite \
                and obj.windowType() in (Qt.Dialog, Qt.Window) and not self.win.quiet:
            QTimer.singleShot(0, obj, lambda: self._lift(obj))
        return False
