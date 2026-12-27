"""Package 93 through the window: what its walks found. Run: python Wp_claude/tests/ui/test_p93_ui.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"))
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p93_ui (ui): SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import page_window  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p93_ui")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p93_")


def settle(n=8):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", Character(hp_rolls=(20,), hit_die=20, hp_current=20))
    s.save()
    w.files.open_name("Hero")
    w.show()
    return s, w


@S.case("catalog-buttons", "Buy and Add of the catalog answer on every kind of entry and on the ready packs: a class level is taken, no error", ([], True))
def _():
    s, w = hero("buttons")
    assert s.dispatch("set_class", class_id="reindzher").ok
    s.set_editor_mode(True)
    broken, w.answer = [], True
    page = page_window.open_page(w, "catalogs").page
    settle()
    first = s.character
    places = [(1, None)] + [(0, page.kind.itemData(i)) for i in range(page.kind.count()) if page.kind.itemData(i)]
    for tab, kind in places:
        page.tabs.setCurrentIndex(tab)
        if kind is not None:
            page.kind.setCurrentIndex(page.kind.findData(kind))
        settle()
        for at in (0, len(page.rows) // 2):
            for key in ("buy", "add"):
                page.select(at)
                try:
                    page.act(key)
                except Exception as e:         # noqa: BLE001 - every one is told
                    broken.append((tab, kind, key, repr(e)))
                s.character = first
    page.tabs.setCurrentIndex(1)
    settle()
    page.select([getattr(r, "id", None) for r in page.rows].index("reindzher_4"))
    page.press("buy")
    return broken, "reind_spells" in [f.fid.split("@")[0] for f in s.character.feats]


if __name__ == "__main__":
    sys.exit(S.run())
