"""Package 81 E (owner 2026-12-23): Lite at its smallest scale (80 %) keeps the design rule "no text under 12 px, no
control under 24 px" (UI/DESIGN_SYSTEM.md): the labels were 9 px, the buttons 22 px, the cross of a plate 19 px.
Run: python Wp_claude/tests/ui/test_p81e.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtCore import QRect
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p81e: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import ds_look_shots as look  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import lite_mode  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p81e")
app = QApplication.instance() or QApplication([])


def lite(scale, editor, page="combat"):
    """The window of Lite on a page at this scale, on a 1366 x 768 screen."""
    d = tempfile.mkdtemp(prefix="wp_p81e_")
    s = Session(os.path.join(d, "characters"), os.path.join(d, "settings"))
    w = MainWindow(s, quiet=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("hero", Character(level=3, bab=2, hp_rolls=(10, 6, 6), hit_die=10, hp_current=20,
                        statuses=(ef.Status("guard", sid="guard", active=False),)))                # its line "off: 1" is a link
    w.files.open_name("hero")
    s.settings("profile_set", mode="lite", pid=s.profile("lite")["id"], scale=scale)
    s.set_editor_mode(editor)
    mode = lite_mode.of(w)
    mode.enter()
    mode.lite.fixed = QRect(0, 0, 1366, 768)
    mode.lite.refresh_all()
    mode.page(page)
    for _ in range(4):
        app.processEvents()
    return mode


@S.case("small-play", "package 81 E: Lite at 80 %: no text under 12 px, no control under 24 px, no cut word",
        ([], [], []))
def _():
    m = lite(80, False)
    return look.small_text(m.lite), look.small_targets(m.lite), look.cut_texts(m.lite)


@S.case("small-editor", "package 81 E: the same in the editor mode: the cross of a plate and its head are 24 px too",
        ([], [], 24))
def _():
    m = lite(80, True)
    return look.small_text(m.lite), look.small_targets(m.lite), m.lite.head()


@S.case("play-head", "package 81 E: out of the editor mode a plate has no head: the block starts at the top", (0, 0))
def _():
    m = lite(80, False)
    plate = next(p for p in m.lite.plates.values() if p.isVisible())
    return m.lite.head(), plate.block.y()


@S.case("big", "package 81 E: at 150 % nothing changed: the head is the row of the layout times the scale", (True, []))
def _():
    m = lite(150, True)
    return m.lite.head() > 24, look.small_text(m.lite)


if __name__ == "__main__":
    sys.exit(S.run())
