"""Package 39 P1 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 6. The menu
View has the item "!" notes... that opens the notes part directly, without the editor mode (the layout editor item
stays disabled outside it); a note added there shows its "!" mark in the window. No shots (no new look).
Run: python Wp_claude/tests/ui/test_p39a.py"""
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
    print("test_p39a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p39a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p39a_")


def started(tag, lang):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character())
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _menu():
    s, w = started("menu", "ru")
    a = w.actions["notes"]
    in_view = a in w.menus["view"].actions()
    return (a.text(), in_view, a.isEnabled(), w.actions["layout_editor"].isEnabled(),
            bool(getattr(s, "editor_mode", False)))


S.case("menu", "decision 6: View has the item; enabled without the editor mode (the layout editor is not)",
       ("\u0417\u0430\u043c\u0435\u0442\u043a\u0438 \u00ab!\u00bb...", True, True, False, False))(_menu)


def _add():
    s, w = started("add", "en")
    w.actions["notes"].trigger()
    dlg = w.notes_dialog
    p = dlg.notes
    p.choose_place("parameters")
    p.text.setText("Check Fort")
    r = p.act("add")
    QAPP.processEvents()
    texts = [m.toolTip() for m in w.note_marks]
    return r.ok, p.list.count(), texts, dlg.windowTitle()


S.case("add", "the dialog adds a note (a settings command) and the window shows its mark",
       (True, 1, ["Check Fort"], "\"!\" notes"))(_add)

if __name__ == "__main__":
    sys.exit(S.run())
