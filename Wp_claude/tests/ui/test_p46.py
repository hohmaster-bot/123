"""Package 46 P2-P4 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the catalog search box in
both tabs (Entries and Ready packs, live, together with the other filters), the types as tabs (All first) each with
its own filters (class abilities: class + level from / to; races: race + module; feats: module), the module filter.
Numbers by hand (as test_pkg46b): 'taumaturg' 2 class abilities; the pack 'Taumaturgija' 1; class abilities levels
4-6: 5; race abilities Ranniag 109. Shots catalog_search_dark.png, catalog_class_filters_dark.png (dark only).
Run: python Wp_claude/tests/ui/test_p46.py"""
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
    print("test_p46: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402
from wp.app import module_view
module_view.put("classic", module_view.ALL)    # package 86 F4: this suite counts every module

S = Suite("test_p46")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p46_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
TAUMA = "\u0442\u0430\u0443\u043c\u0430\u0442\u0443\u0440\u0433"


def page(tag, lang="en"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    return s, w, open_page(w, "catalogs").page


def tab(p, kind):
    p.types.setCurrentIndex(1 + list(ui_data.catalog_kinds()).index(kind) if kind else 0)
    QAPP.processEvents()


def rows(p):
    return [r for r in p.rows if r is not None]


def _search():
    s, w, p = page("search")
    tab(p, "class_abilities")
    p.search.setText(TAUMA)
    QAPP.processEvents()
    entries = sorted(r.id for r in rows(p))
    p.show_packs()
    QAPP.processEvents()
    kept = p.search.text() == TAUMA
    packs = [r.id for r in rows(p)]
    p.search.setText("")
    QAPP.processEvents()
    every = len(rows(p))
    w.close()
    return entries, kept, packs, every


# owner P2: the search in the Entries tab (2 abilities) and, kept, in the Ready packs tab (the pack); cleared: 54 packs (package 49)
S.case("search", "Entries + 'taumaturg' -> shield and barrier; Ready packs keep the text -> the pack; cleared -> 43",
       (["koldun_tauma_barrier", "koldun_tauma_shield"], True, ["koldun_tauma"], 74))(_search)


def _tabs():
    s, w, p = page("tabs")
    first = p.types.tabText(0), p.types.count() == 1 + len(ui_data.catalog_kinds())
    tab(p, "class_abilities")
    cls = sorted(p.field_boxes), sorted(p.range_boxes), p.kind.currentData()
    lo, hi = p.range_boxes["level"]
    lo.setCurrentIndex(lo.findData("4"))
    hi.setCurrentIndex(hi.findData("6"))
    QAPP.processEvents()
    ranged = len(rows(p))
    tab(p, "race_abilities")
    races = sorted(p.field_boxes), sorted(p.range_boxes)
    mod = p.field_boxes["module"]
    mod.setCurrentIndex(mod.findData("ranniag"))
    QAPP.processEvents()
    ranniag = len(rows(p))
    tab(p, "feats")
    feats = sorted(p.field_boxes)
    w.close()
    return first, cls, ranged, races, ranniag, feats


# owner P3: All tab first, one tab per type; class abilities: class + the level range (4-6 -> 5); races: race + module
# (Ranniag 109); feats: module only
S.case("type-tabs", "All first + one tab per type; class abilities class + level range (4-6: 5, package 88: + 3 = 8); race abilities race "
       "+ module (Ranniag 109); feats module", (("All types", True), (["class"], ["level"], "class_abilities"), 8,
                                                (["module", "race"], []), 109, ["module"]))(_tabs)


def _shots():
    s, w, p = page("shot", "ru")
    w.set_setting("theme", "dark")
    p.block.resize(1000, 620)
    tab(p, "class_abilities")
    p.search.setText(TAUMA)
    QAPP.processEvents()
    a = os.path.join(SHOTS, "catalog_search_dark.png")
    p.block.grab().save(a)
    p.search.setText("")
    lo, hi = p.range_boxes["level"]
    lo.setCurrentIndex(lo.findData("1"))
    hi.setCurrentIndex(hi.findData("2"))
    c = p.field_boxes["class"]
    c.setCurrentIndex(c.findData("koldun"))
    QAPP.processEvents()
    b = os.path.join(SHOTS, "catalog_class_filters_dark.png")
    p.block.grab().save(b)
    w.close()
    return os.path.getsize(a) > 0 and os.path.getsize(b) > 0


S.case("shots", "the catalog with the search, the class ability filters (dark; the owner looks at them)", True)(_shots)

if __name__ == "__main__":
    sys.exit(S.run())
