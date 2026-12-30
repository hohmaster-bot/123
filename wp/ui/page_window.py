"""Own windows of the top menus "Settings" and "Catalog" (package 36 P1.3; owner: these are top menus next to View and
Help, not tabs of the right column). A PageWindow hosts one tab page (tab_settings.SettingsPage,
tab_catalogs.CatalogsPage) and gives it the host API the pages use (win, item, run, step); it is a non-blocking dialog
that takes the size of its content or the size the owner dragged it to (SizedDialog). The main window refreshes the
open page windows on every Session topic and after a settings change.
"""
import importlib

from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QVBoxLayout

from wp.i18n import i18n
from wp.ui import big_tabs
from wp.ui import components as cp
from wp.ui import ns_look as lk
from wp.ui import screen_pick
from wp.ui.dialog_size import SizedDialog
from wp.ui.shell_data import SHELL

PAGES = {"settings": ("wp.ui.tab_settings", "SettingsPage"), "catalogs": ("wp.ui.tab_catalogs", "CatalogsPage"),
         "statuses": ("wp.ui.status_window", "StatusWindowPage"),     # package 56: the status window
         "injuries": ("wp.ui.tab_pages", "InjuriesPage"),             # package 70 D: a click on OT
         "rest": ("wp.ui.tab_pages", "RestPage"),                     # package 70 E: "Rest" of the combat actions
         "own": ("wp.ui.ns_own", "OwnPage"),                          # package 99: the player's own things
         "feats": ("wp.ui.ns_feats", "FeatsPage")}                    # queue task 60 A: the tree of the feats
NEW_PAGES = {"catalogs": ("wp.ui.ns_catalog", "NewCatalog")}          # package 95: the pages of the new screen
TITLES = {"injuries": "tab.injuries", "rest": "tab.rest", "feats": "ns.feats.title", "own": "own.title"}
BIG = ("catalogs", "feats", "own")            # they take the place beside the main window
NEWLINE = "\n"


def result_text(win, r):
    """What the message line says after a command: the refusal, or (package 58, P8, GP30) the warnings."""
    text = "" if r.ok else i18n.text_for(r, win.lang())
    if r.ok:
        from wp.app import ui_data
        text = NEWLINE.join(ui_data.warning_texts(win.session, win.tr, (getattr(r, "info", None) or {}).get("warnings", ())))
    if text:
        win.messages.append(text)
    return text


class PageWindow(SizedDialog, QDialog):
    LEAST = tuple(SHELL["page_window"])    # package 77: the statuses, the rest, the injuries opened 278 px wide, the buttons were cut

    def __init__(self, win, page_id):
        super().__init__(win)
        self.win, self.session, self.page_id = win, win.session, page_id
        self.item, self.pid = {"id": "window:" + page_id}, page_id
        lay = QVBoxLayout(self)
        mod, cls = NEW_PAGES[page_id] if page_id in NEW_PAGES and screen_pick.is_new(win) else PAGES[page_id]
        self.page = getattr(importlib.import_module(mod), cls)(self)
        if getattr(self.page, "expand_button", None) is not None:
            self.page.expand_button.hide()     # an own window has nothing to expand over
        self.back = None                       # package 101, B1: the same way back as an unfolded tab, Esc does the same
        if screen_pick.is_new(win):
            top = self.top = QHBoxLayout()
            top.addStretch(1)
            lay.addLayout(top)
        lay.addWidget(self.page, 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        lay.addWidget(self.message)
        self.retranslate(win.tr)
        self.refresh(win.session)
        self.setup_size(win, "page:" + page_id)

    def retranslate(self, tr):
        self.setWindowTitle(tr(TITLES.get(self.page_id, "menu." + self.page_id)))
        self.page.retranslate(tr)
        if hasattr(self, "top"):
            from wp.ui import ns_wide
            if self.back is not None:
                self.back.deleteLater()
            self.back = ns_wide.back_button(tr, self.close, float(lk.INK["scale"]))
            self.back.setAutoDefault(False)
            self.top.addWidget(self.back)

    def refresh(self, session):
        """Only while somebody can see it (package 77): a closed window catches up when it is opened again."""
        self.stale = not (self.isVisible() or self.win.quiet or self.page.session is None)
        cp.outdated(self.message, session.character)
        if not self.stale:
            self.page.refresh(session)

    def showEvent(self, event):
        super().showEvent(event)
        if self.stale:
            self.stale = False
            self.page.refresh(self.session)

    def _result(self, r):
        text = result_text(self.win, r)
        cp.say(self.message, text, cp.WARNING if r.ok else cp.ERROR)
        self.message.setVisible(bool(text))
        cp.outdated(self.message, self.session.character)
        return r

    def run(self, command, **params):
        return self._result(self.session.dispatch(command, **params))

    def step(self, result):
        return self._result(result)


def open_page(win, page_id):
    """Open (or bring back) the own window of a top menu page; tests (quiet) get it without showing it."""
    pw = win.page_windows.get(page_id)
    if pw is None:
        pw = PageWindow(win, page_id)
        win.page_windows[page_id] = pw
    else:
        pw.refresh(win.session)
    placed = page_id in BIG and big_tabs.place_window(win, pw)     # package 79: a small main window
    if not win.quiet:
        pw.show()
        pw.raise_()
        if placed:
            pw.fitted = (pw.width(), pw.height())    # what the content made of it is not the player's size
    return pw


def open_injuries(win):
    """Package 70 D (the owner): a click on OT anywhere = the window "Injuries" with the OT field ready for typing."""
    pw = open_page(win, "injuries")
    if not win.quiet:
        pw.activateWindow()
    pw.page.edit_ot()
    return pw
