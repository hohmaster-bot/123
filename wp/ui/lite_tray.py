"""The icon at the clock (package 75 D; approved in package 32): green = Lite is on the screen, grey = folded or the full
window, an orange corner = the clicks go through. A click: Lite folds / unfolds, the full window comes to the front. Its menu
is also the menu of the Lite bar. The actions are the methods of wp/ui/lite_mode.py."""
from PySide6.QtCore import QObject
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMenu, QSystemTrayIcon

from wp.ui import lite_pick
from wp.ui.overlay_win import tray_pixmap

ACTIONS = ("full", "lite", None, "fold", "through", "editor", "pages", "menus", "settings", None, "exit")
CHECKED = ("full", "lite", "through", "editor")
LINES, TAB = "\n", "\t"


class Tray(QObject):
    def __init__(self, mode):
        super().__init__()
        self.mode, self.icon, self.menu, self.acts = mode, None, QMenu(), {}
        for key in ACTIONS:
            if key is None:
                self.menu.addSeparator()
                continue
            self.acts[key] = self.menu.addAction("")
            self.acts[key].setCheckable(key in CHECKED)
            self.acts[key].triggered.connect(lambda _=False, k=key: mode.act(k))

    def start(self):
        if self.icon is None and QSystemTrayIcon.isSystemTrayAvailable():
            self.icon = QSystemTrayIcon(self)
            self.icon.setContextMenu(self.menu)
            self.icon.activated.connect(lambda why: self.click() if why == QSystemTrayIcon.Trigger else None)
        self.show_state()
        if self.icon is not None:
            self.icon.show()

    def click(self):
        return self.mode.fold() if self.mode.on else self.mode.raise_full()

    def tooltip(self):
        m, tr = self.mode, self.mode.win.tr
        state = "lite.state.full" if not m.on else "lite.state.folded" if m.folded else "lite.state.shown"
        return LINES.join([tr(state)] + ([tr("lite.state.through")] if m.passing else []))

    def show_state(self):
        m = self.mode
        for key, a in self.acts.items():
            a.setText(TAB.join(x for x in (m.name(key), m.key_of(key)) if x))
        self.acts["full"].setChecked(not m.on)
        self.acts["lite"].setChecked(m.on)
        self.acts["through"].setChecked(m.passing)
        self.acts["editor"].setChecked(bool(m.win.session.editor_mode))
        for key in ("fold", "through"):
            self.acts[key].setEnabled(m.on)
        self.acts["pages"].setVisible(lite_pick.shown(m.win) == lite_pick.PANELS)      # package 96: the parts at the corners have none
        if self.icon is not None:
            self.icon.setIcon(QIcon(tray_pixmap(m.on and not m.folded, m.passing)))
            self.icon.setToolTip(self.tooltip())

    def stop(self):
        if self.icon is not None:
            self.icon.hide()
            self.icon = None
