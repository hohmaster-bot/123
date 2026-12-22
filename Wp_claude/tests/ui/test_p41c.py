"""Package 41 P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 1. The
catalog window has, only in the editor mode, Edit / New entry / Duplicate / Delete / Reset / Export file / Import
file; Edit opens the generic form of the entry; a shipped entry cannot be deleted (the refusal text is shown).
Run: python Wp_claude/tests/ui/test_p41c.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p41c: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p41c")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p41c_")
KEYS = ("edit_entry", "new_entry", "duplicate", "delete", "reset", "export_file", "import_file")


def page(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character())
    w.character_changed()
    QAPP.processEvents()
    pw = open_page(w, "catalogs")
    pw.show()
    QAPP.processEvents()
    return s, w, pw.page


def pick(p, eid):
    p.select([getattr(r, "id", None) for r in p.rows].index(eid))
    QAPP.processEvents()


def _visible():
    s, w, p = page("vis")
    off = [p.buttons[k].isVisible() for k in KEYS]
    w.actions["editor"].trigger()
    QAPP.processEvents()
    return off, [p.buttons[k].isVisible() for k in KEYS]


S.case("editor-only", "decision 2: the editing buttons only in the editor mode; package 79b: \"Create...\" and \"Create from this\" in play too", ([False, True, True, False, False, False, False], [True] * 7))(
    _visible)


def _edit():
    s, w, p = page("edit")
    w.actions["editor"].trigger()
    p.kind.setCurrentIndex(p.kind.findData("feats"))
    QAPP.processEvents()
    pick(p, "toughness")
    d = p.act("edit_entry")
    d.set_text("cost", "250")
    ok = d.save()
    QAPP.processEvents()
    pick(p, "toughness")
    p.act("delete")
    return ok, w.tr("tabs_page.layer." + p.selected().layer), w.messages[-1]     # package 79b: no layer column


S.case("edit", "decision 1: Edit -> the form; cost 250 saved -> the entry is an override (layer 'changed'); Delete of a shipped "
       "entry refused with its text", (True, "changed",
                                 "toughness is a shipped entry: edit it (an own copy) or reset it, it cannot be deleted"))(
    _edit)

if __name__ == "__main__":
    sys.exit(S.run())
