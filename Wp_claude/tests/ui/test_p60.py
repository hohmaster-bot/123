"""Package 60 P6 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the visual pass of the
Russian interface. Klementin (make_clementine) in Russian, dark theme, the editor mode on (every editor dialog
opens). Every tab of the tab bar and every main dialog / page window (menus Character, View, Settings, Catalog, the
Sources dialog, the rules dialog) is shot into tests/ui_shots/ru_*_dark.png, and every visible label, button and
table header is measured: a text wider than its widget (cut off) is listed. Expected: no cut-off text (fixed by
widths or a tooltip, never by a shorter meaning); no raw key or English word of the window texts.
Run: python Wp_claude/tests/ui/test_p60.py"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import (QAbstractButton, QApplication, QHeaderView, QLabel, QTabBar, QWidget)
except ImportError:
    print("test_p60: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p60")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p60_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
SLACK = 2                                   # px: rounding of the text measure
RAW_KEY = re.compile(r"(?<![A-Za-z])(source|number|tip|sources|layer|reason|settings|rules|catalog|form|menu|"
                     r"tabs_page|gear|choice)\.[a-z_]+")
ENGLISH = re.compile(r"\b(the|of|and|is|not|with|for|to)\b")
DIALOG_ACTIONS = ("sheet_editor", "records_editor", "class_card", "hp_rolls", "choices", "statuses", "theme_editor",
                  "layout_editor", "notes")
PAGES = ("settings", "catalogs")


def klementin(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.resize(1280, 800)
    w.choose_theme("dark")
    s.set_editor_mode(True)
    w.show()
    QAPP.processEvents()
    return s, w


def _plain(text):
    return re.sub(r"<[^>]+>", "", text or "")


def cut_off(root, where):
    """Visible texts wider than their widget: a label (no word wrap), a button, a table / tab header."""
    out = []
    for wd in [root] + root.findChildren(QWidget):
        if not wd.isVisible() or wd.width() <= 1:
            continue
        if isinstance(wd, QLabel) and wd.text() and not wd.wordWrap() and wd.pixmap().isNull():
            fm = wd.fontMetrics()
            need = max(fm.horizontalAdvance(ln) for ln in _plain(wd.text()).split("\n"))
            m = wd.contentsMargins()
            have = wd.width() - m.left() - m.right() - 2 * max(0, wd.margin()) - max(0, wd.indent())
            if need > have + SLACK:
                out.append("%s: label %r needs %d px, has %d" % (where, _plain(wd.text())[:60], need, have))
        elif isinstance(wd, QAbstractButton) and wd.text():
            need, have = wd.sizeHint().width(), wd.width()
            if need > have + SLACK:
                out.append("%s: button %r needs %d px, has %d" % (where, wd.text()[:60], need, have))
        elif isinstance(wd, QHeaderView):
            model = wd.model()
            if model is None:
                continue
            fm = wd.fontMetrics()
            from PySide6.QtCore import Qt
            n = model.columnCount() if wd.orientation() == Qt.Horizontal else 0
            for i in range(n):
                if wd.isSectionHidden(i):
                    continue
                text = str(model.headerData(i, Qt.Horizontal) or "")
                need = max(wd.sectionSizeHint(i), fm.horizontalAdvance(text))   # the text with the style's margins
                if text and need > wd.sectionSize(i) + SLACK:
                    out.append("%s: column %r needs %d px, has %d" % (where, text[:60], need, wd.sectionSize(i)))
        elif isinstance(wd, QTabBar):
            for i in range(wd.count()):
                if wd.tabText(i) and wd.isTabVisible(i) and wd.tabRect(i).width() + SLACK < wd.tabSizeHint(i).width():
                    out.append("%s: tab %r cut" % (where, wd.tabText(i)))
    return out


def raw_texts(root, where):
    """Window texts showing a raw key ("reason.x") or English words."""
    out = []
    for wd in [root] + root.findChildren(QWidget):
        if not wd.isVisible():
            continue
        texts = []
        if isinstance(wd, (QLabel, QAbstractButton)):
            texts.append(_plain(wd.text()))
        texts.append(wd.toolTip() or "")
        for t in texts:
            if t and (RAW_KEY.search(t) or ENGLISH.search(t)):
                out.append("%s: %r" % (where, t[:80]))
    return out


def shot(widget, name):
    os.makedirs(SHOTS, exist_ok=True)
    return bool(widget.grab().save(os.path.join(SHOTS, name), "PNG"))


def _tabs():
    s, w = klementin("tabs")
    tabs = w.blocks["tabs"]
    found, shots, raws = [], [], []
    for tab in tabs.tabs:
        tabs.select(tab)
        QAPP.processEvents()
        shots.append(shot(w, "ru_tab_%s_dark.png" % tab))
        found += cut_off(w, "tab " + tab)
        raws += raw_texts(w, "tab " + tab)
    return len(tabs.tabs) > 10, all(shots), sorted(set(found)), sorted(set(raws))


def _new_tops(before):
    return [t for t in QApplication.topLevelWidgets() if t not in before and not isinstance(t, MainWindow)
            and t.metaObject().className() not in ("QMenu", "QToolTip")]


def _dialogs():
    s, w = klementin("dialogs")
    found, shots, raws, opened = [], [], [], []

    def take(name, opener):
        before = set(QApplication.topLevelWidgets())
        opener()
        QAPP.processEvents()
        tops = _new_tops(before)
        for i, d in enumerate(tops):
            d.resize(max(d.width(), 900), max(d.height(), 600))
            d.show()
            QAPP.processEvents()
            shots.append(shot(d, "ru_dlg_%s%s_dark.png" % (name, "" if i == 0 else "_%d" % i)))
            found.extend(cut_off(d, "dialog " + name))
            raws.extend(raw_texts(d, "dialog " + name))
            d.hide()
        opened.append(bool(tops))
    for key in DIALOG_ACTIONS:
        take(key, w.actions[key].trigger)
    from wp.ui.page_window import open_page
    from wp.ui.rules_dialog import open_rules
    from wp.ui.sources_dialog import open_sources
    for page in PAGES:
        def op(pg=page):
            pw = open_page(w, pg)
            pw.show()
        take("page_" + page, op)
    take("sources_ac", lambda: open_sources(w, "hp_max").show())
    take("rules", lambda: open_rules(w).show())
    return all(opened), len(opened), all(shots), sorted(set(found)), sorted(set(raws))


S.case("v-tabs", "P6: every tab in Russian is shot (dark); no text is cut off; no raw key / English word",
       (True, True, [], []))(_tabs)
S.case("v-dialogs", "P6: every main dialog and page window opens in Russian and is shot (dark); no text cut off; "
       "no raw key / English word", (True, len(DIALOG_ACTIONS) + len(PAGES) + 2, True, [], []))(_dialogs)


def _flow():
    """Six wide buttons in a 220 px wide FlowLayout: they wrap onto rows; none passes the right edge or is squeezed."""
    from PySide6.QtCore import QRect
    from PySide6.QtWidgets import QPushButton, QWidget
    from wp.ui.flow_layout import FlowLayout
    box = QWidget()
    lay = FlowLayout(box)
    buttons = [QPushButton("X" * 12, box) for _ in range(6)]
    for b in buttons:
        lay.addWidget(b)
    one_row = buttons[0].sizeHint().height()
    lay.setGeometry(QRect(0, 0, 220, lay.heightForWidth(220)))
    return (lay.heightForWidth(220) > one_row, all(b.geometry().right() < 220 for b in buttons),
            all(b.width() >= b.sizeHint().width() for b in buttons))


S.case("v-flow", "P6: a row of buttons wraps instead of widening the window (each button keeps its full text)",
       (True, True, True))(_flow)

if __name__ == "__main__":
    sys.exit(S.run())
