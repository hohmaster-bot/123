"""Package 50: the UI driver kit of the player walkthrough (offscreen PySide6).

Every step goes through the WINDOW: menu actions are triggered, buttons clicked, fields typed, hovers read
(toolTip), tabs chosen. A step that the window cannot reach is recorded as a finding; when the walkthrough needs it
to go on, the kit runs a WORKAROUND (a marked Session call) and says so in the problem column.
Rows: Kit.rec(step, where, how, works, hover, ru, shot, problem). Screenshots: Wp_claude/tests/ui_shots/wt_<id>.png.
"""
import os
import re
import shutil
import sys
import tempfile

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)
SHOTS = os.path.join(ROOT, "Wp_claude", "tests", "ui_shots")

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)

from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QLabel, QTableWidget,  # noqa: E402
                               QTabBar, QWidget)

from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
KEY_RE = re.compile(r"^[a-z][a-z0-9_]*(\.[a-z0-9_]+)+$")        # an i18n key shown instead of a text
LATIN_RE = re.compile(r"[A-Za-z]{4,}")
CYR_RE = re.compile(u"[\u0400-\u04ff]")
YES, NO, PART = "yes", "no", "partly"
WINDOW_SIZE = (1500, 950)


def pump(n=3):
    for _ in range(n):
        QAPP.processEvents()


def widget_texts(root, data=False):
    """The visible texts of a widget tree: labels, buttons, tab bars, combo items (table cells only with data)."""
    out = []
    for w in [root] + root.findChildren(QWidget):
        if not w.isVisibleTo(root) and w is not root:
            continue
        if isinstance(w, QLabel):
            out.append(w.text())
        elif isinstance(w, QAbstractButton):
            out.append(w.text())
        elif isinstance(w, QTabBar):
            out += [w.tabText(i) for i in range(w.count())]
        elif isinstance(w, QComboBox):
            out += [w.itemText(i) for i in range(w.count())]
        elif data and isinstance(w, QTableWidget):
            for r in range(w.rowCount()):
                for c in range(w.columnCount()):
                    it = w.item(r, c)
                    if it is not None:
                        out.append(it.text())
    return [t for t in out if t and t.strip()]


ALLOWED_LATIN = ("RU", "EN", "JSON", "DR", "CMB", "CMD", "BAB", "OK", "Classic", "Godbound", "Ranniag", "HTML")


def ru_problems(texts):
    """i18n keys shown as text; latin words in a Russian text (abbreviations and module names allowed)."""
    bad = []
    for t in texts:
        plain = re.sub(r"<[^>]+>", "", t)
        if KEY_RE.match(plain.strip()):
            bad.append("key: " + plain.strip())
            continue
        if not CYR_RE.search(plain):
            words = [w for w in LATIN_RE.findall(plain) if w not in ALLOWED_LATIN]
            if words:
                bad.append("latin: " + plain.strip()[:60])
    return bad


class Kit(object):
    def __init__(self, tag="wt"):
        self.tmp = tempfile.mkdtemp(prefix="wp_wt50_" + tag + "_")
        self.chars = os.path.join(self.tmp, "characters")
        self.session = Session(self.chars, os.path.join(self.tmp, "settings"))
        self.win = MainWindow(self.session, quiet=True, system_dark=True)
        self.win.resize(*WINDOW_SIZE)
        self.win.show()
        self.win.set_setting("language", "ru")
        pump()
        self.rows = []
        self.findings = []

    # ------------------------------------------------------------ records
    def rec(self, step, where, how, works, hover="-", ru="-", shot="", problem=""):
        self.rows.append((step, where, how, works, hover, ru, shot, problem))
        return works

    def shot(self, sid, widget=None):
        pump()
        w = widget or self.win
        path = os.path.join(SHOTS, "wt_%s.png" % sid)
        w.grab().save(path)
        return "wt_%s.png" % sid

    def ru(self, widget=None, data=False):
        bad = ru_problems(widget_texts(widget or self.win, data))
        return (YES, "") if not bad else (NO, "; ".join(sorted(set(bad))[:6]))

    # ------------------------------------------------------------ window helpers
    def tr(self, key, **kw):
        return self.win.tr(key, **kw)

    def act(self, key):
        a = self.win.actions.get(key)
        if a is None:
            return False
        if not a.isEnabled():
            return False
        a.trigger()
        pump()
        return True

    def editor(self, on=True):
        a = self.win.actions["editor"]
        if a.isChecked() != on:
            a.trigger()
        pump()

    def tab(self, tid):
        """The page of a tab; package 70: the combat panel is always on the screen, the rest is a window."""
        if tid == "combat":
            return None
        if tid == "rest":
            from wp.ui.page_window import open_page
            page = open_page(self.win, tid).page
            pump()
            return page
        tabs = self.win.blocks["tabs"]
        tabs.select(tid)
        pump()
        return self.win.blocks["tabs"].pages.get(tid)

    def catalog(self):
        self.act("top.catalog")
        return self.win.page_windows["catalogs"].page

    def cat_select(self, page, kind, eid, packs=False):
        """Choose the type tab (or the packs tab), clear the search, select the row of eid."""
        page.show_packs(packs)
        pump()
        if not packs:
            from wp.app import ui_data
            kinds = ui_data.catalog_kinds()
            page.types.setCurrentIndex(kinds.index(kind) + 1)
        page.search.setText("")
        pump()
        for i, r in enumerate(page.rows):
            if r is not None and r.id == eid and (packs or r.kind == kind):
                page.select(i)
                pump()
                return True
        return False

    def press(self, page, key):
        b = page.buttons[key]
        if not b.isEnabled() or b.isHidden():
            return None, b.toolTip()
        b.click()
        pump()
        return True, b.toolTip()

    def last_message(self):
        return self.win.messages[-1] if self.win.messages else ""

    def char(self):
        return self.session.character

    def reopen(self, name):
        """A new Session and window on the same folders (the app started again), then Character > Open."""
        try:
            self.win.hide()
            self.win.deleteLater()
        except RuntimeError:
            pass
        self.session = Session(self.chars, os.path.join(self.tmp, "settings"))
        self.win = MainWindow(self.session, quiet=True, system_dark=True)
        self.win.resize(*WINDOW_SIZE)
        self.win.show()
        pump()
        self.win.files.open_name(name)
        pump()
        return self.win

    def close(self):
        try:
            self.win.hide()
            self.win.deleteLater()
            pump()
        finally:
            shutil.rmtree(self.tmp, ignore_errors=True)


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in r) + " |")
    return "\n".join(out)
