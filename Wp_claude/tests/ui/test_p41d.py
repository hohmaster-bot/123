"""Package 41 P4 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 1. Settings >
"Rule constants..." and Character > "Pools, attacks, maneuvers..." (editor mode only): a constant found by the
search is set and reset; a new pool is added and shows in the resources block (its form opens).
Run: python Wp_claude/tests/ui/test_p41d.py"""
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
    print("test_p41d: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui import records_dialog, rules_dialog  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p41d")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p41d_")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character())
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _gate():
    s, w = started("gate")
    off = rules_dialog.open_rules(w), records_dialog.open_records(w), w.actions["records_editor"].isEnabled()
    w.actions["editor"].trigger()
    QAPP.processEvents()
    return off, w.actions["records_editor"].isEnabled()


S.case("editor-only", "decision 2: both editors only in the editor mode", ((None, None, False), True))(_gate)


def _rules():
    s, w = started("rules")
    w.actions["editor"].trigger()
    d = rules_dialog.open_rules(w)
    d.search.setText("fight_minus")
    QAPP.processEvents()
    n = d.table.rowCount()
    d.pick("comfort.fight_minus")
    d.value.setText("2")
    d.set_value()
    set_ = s.character.rules_settings.constants.get("comfort.fight_minus"), d.table.item(0, 4).text()
    d.value.setText("x")
    d.set_value()
    bad = d.message.text()
    d.reset()
    return n, set_, bad, dict(s.character.rules_settings.constants)


S.case("rules", "decision 1: search -> 1 row; set 2 (changed); 'x' refused with its message; reset -> default",
       (1, (2, "yes"), "\u2716 Comfort per fight: minus: \"x\" is not a whole number", {}))(_rules)


def _pool():
    s, w = started("pool")
    w.actions["editor"].trigger()
    d = records_dialog.open_records(w)
    f = d.act("add")
    f.set_text("max", "4")
    f.save()
    QAPP.processEvents()
    w.character_changed()
    QAPP.processEvents()
    return [p.name for p in s.character.pools], sorted(k for k in w.blocks["resources"].rows if k.startswith("pool:"))


S.case("pool", "decision 1: Add a pool -> its form (max 4) -> the pool row in the resources block",
       (["New pool"], ["pool:new_pool"]))(_pool)

if __name__ == "__main__":
    sys.exit(S.run())
