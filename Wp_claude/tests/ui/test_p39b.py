"""Package 39 P2 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decisions 2, 3. The
catalog window has two filters that work together: source (All + every label of the loaded files) and type (All +
every catalog kind); Ranniag + races lists the 9 races of the file ranniag.json; the rows show type and source.
Run: python Wp_claude/tests/ui/test_p39b.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p39b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p39b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p39b_")


def page(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character())
    w.character_changed()
    QAPP.processEvents()
    return open_page(w, "catalogs").page


def combo(c):
    return [c.itemText(i) for i in range(c.count())]


def _filters():
    p = page("filters")
    sources = combo(p.source)
    all_rows = p.table.rowCount()
    p.source.setCurrentIndex(p.source.findData("ranniag"))
    p.kind.setCurrentIndex(p.kind.findData("races"))
    QAPP.processEvents()
    n = p.table.rowCount()
    cells = [p.table.item(0, c).text() for c in (2, 3)]
    p.kind.setCurrentIndex(p.kind.findData("trainings"))
    return sources, combo(p.kind)[0], all_rows, n, cells, p.table.rowCount()


S.case("filters", "decisions 2, 3: All + 3 labels; All types first; 154 rows; Ranniag + races 9 (type Races, source "
       "Ranniag); Ranniag + trainings 1",
       (["All sources", "Core", "Godbound", "Ranniag"], "All types", 154, 9, ["Races", "Ranniag"], 1))(_filters)

if __name__ == "__main__":
    sys.exit(S.run())
