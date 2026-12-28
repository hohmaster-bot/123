"""Package 74: the window with Klementin and the steps of the player at the quick panel (test_p74a, test_p74d)."""
import os
import shutil
import sys
import tempfile

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import QEvent, QPoint, Qt
    from PySide6.QtGui import QFontMetrics, QPixmap
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QLineEdit, QSizeGrip, QSplitter
except ImportError:
    print("test_p74: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Feat, Item, Usage  # noqa: E402
from wp.ui.quick_panel import BOTTOM, RIGHT  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p74a_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
CHARS = os.path.join(HERE, "..", "characters")
CTRL = Qt.ControlModifier


def settle(n=4):
    """Like the loop of the program: what was closed is really deleted too (processEvents alone never does it, so the
    windows of a long suite stayed in the memory until the process fell; package 89A)."""
    for _ in range(n):
        QAPP.processEvents()
    QAPP.sendPostedEvents(None, QEvent.DeferredDelete)


def hero(tag, size=(1366, 768), theme="dark", source=mk.PATH, before=None):
    for old in QAPP.topLevelWidgets():         # the window of the case before: the keys go to the active window
        old.close()
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    if before is not None:
        before(w)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(source, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.choose_theme(theme)
    w.resize(*size)
    w.show()
    w.activateWindow()
    settle()
    return s, w, w.blocks["quick_access"].panel


def put(p, i, kind, oid, search=""):
    """The way of the player: a click on an empty cell, the kind, the row, "Put in the cell"."""
    QTest.mouseClick(p.cells[i], Qt.LeftButton)
    dlg = p.dialog
    dlg.kinds[kind].click()
    if search:
        dlg.search.setText(search)
    ids = [r[0] for r in dlg.rows]
    dlg.list.setCurrentRow(ids.index(oid))
    dlg.ok.click()
    settle()


def click(p, i):
    QTest.mouseClick(p.cells[i], Qt.LeftButton)
    settle()


def old_buttons(w):
    for k, d in (("Drink", 1), ("Drop", -2)):
        w.session_settings("quick_add", button={"label": k, "action": {
            "command": "adjust_value", "params": {"resource": "mana", "delta": d}}})
    w.session_settings("quick_add", button={"label": "Under", "group": "resource:mana", "action": {
        "command": "adjust_value", "params": {"resource": "mana", "delta": 3}}})


POTION = Item("potion", u"\u0417\u0435\u043b\u044c\u0435", quantity=2, consumable=True)
FEATS = (Feat("breath", "Breath", usage=Usage(charges_max=2, charges_current=2, cooldown_rounds=3)),)


def things(s):
    s.dispatch("add_entry", collection="items", record=POTION)
    s.dispatch("add_entry", collection="feats", record=FEATS[0])
