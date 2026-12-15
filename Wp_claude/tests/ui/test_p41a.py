"""Package 41 P1 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decisions 2, 3. The
menu Character > Character sheet... opens the generic form of the sheet only in the editor mode; a bad value shows
its message and nothing is saved; good values are saved by commands. Shot sheet_editor_dark.png.
Run: python Wp_claude/tests/ui/test_p41a.py"""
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
    print("test_p41a: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import form_dialog  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p41a")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p41a_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def started(tag, lang="en"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character())
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _gate():
    s, w = started("gate")
    off = w.actions["sheet_editor"].isEnabled(), form_dialog.open_form(w, "sheet")
    w.actions["editor"].trigger()
    QAPP.processEvents()
    return off, w.actions["sheet_editor"].isEnabled()


S.case("editor-only", "decision 2: the sheet editor is off outside the editor mode, on inside", ((False, None), True))(
    _gate)


def _save():
    s, w = started("save")
    w.actions["editor"].trigger()
    w.actions["sheet_editor"].trigger()
    d = w.form_dialog
    d.set_text("ability:str:base", "abc")
    bad = d.save(), d.message.text(), s.character.abilities["str"].base
    d.set_text("ability:str:base", "16")
    d.set_text("size", "small")
    ok = d.save(), s.character.abilities["str"].base, s.character.size
    return bad, ok


S.case("save", "decision 2: a bad stat -> the message, nothing saved; 16 and small saved by commands",
       ((False, "\u2716 Strength (base): \"abc\" is not a whole number", 10), (True, 16, "small")))(_save)


def _shot():
    s, w = started("shot", "ru")
    w.set_setting("theme", "dark")
    w.actions["editor"].trigger()
    w.actions["sheet_editor"].trigger()
    d = w.form_dialog
    d.resize(520, 700)
    QAPP.processEvents()
    path = os.path.join(SHOTS, "sheet_editor_dark.png")
    d.grab().save(path)
    return os.path.getsize(path) > 0


S.case("shot", "the sheet editor (dark; the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
