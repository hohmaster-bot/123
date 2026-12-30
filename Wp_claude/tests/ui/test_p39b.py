"""Package 39 P2 / P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decisions 2-5. The
catalog window has two filters that work together: source (All + every label of the loaded files) and type (All +
every catalog kind); Ranniag + races lists the 9 races of the file ranniag.json (package 40: the race packs); the rows show type and source.
P3: Ranniag + race abilities lists 65 entries, each with its race; Buy / Add on the selected entry (greyed with the
reason on hover); Add Mordon type 5, then Buy its buy-out (500). Shot catalog_dark.png (dark only, owner decision 1).
Run: python Wp_claude/tests/ui/test_p39b.py"""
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
    print("test_p39b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402
from wp.app import module_view
module_view.put("classic", module_view.ALL)    # package 86 F4: this suite counts every module

S = Suite("test_p39b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p39b_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def page(tag, lang="en"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    return open_page(w, "catalogs").page


NAME5 = next(e["name"] for e in __import__("wp.catalog.store", fromlist=["x"]).load_shipped("race_abilities").entries
             if e["id"] == "goddess_of_humanity")


MORDON = next(e["name"] for e in __import__("wp.catalog.store", fromlist=["x"]).load_shipped("packs").entries
              if e["id"] == "mordon")


def combo(c):
    return [c.itemText(i) for i in range(c.count())]


def _filters():
    p = page("filters")
    sources = combo(p.source)
    all_rows = p.table.rowCount()
    p.source.setCurrentIndex(p.source.findData("ranniag"))
    p.kind.setCurrentIndex(p.kind.findData("packs"))
    QAPP.processEvents()
    n = p.table.rowCount()
    cells = list(p.cols)                        # package 79b: one source and one type = no such columns
    p.kind.setCurrentIndex(p.kind.findData("trainings"))
    return sources, combo(p.kind)[0], all_rows, n, cells, p.table.rowCount()


S.case("filters", "package 89B: + 119 of the Mekhanik; decisions 2, 3: All + 3 labels; All types first; 464 rows (290 + 3 classes + 134 class abilities + 42 class packs + 3 mechanics + 3 summon templates + 10 tower base buffs, packages 45-49); Ranniag + packs 9 "
       "(package 40 P3: "
       "the race packs; type Ready packs, source Ranniag); Ranniag + trainings 1; package 53: + the label Pathfinder 1e and 2905 classic spells = 3391; package 54: + 9 metamagic feats = 3400; package 55: - the qualification sample + 23 core purchase trainings + the feat Gramotnost = 3423; package 56: + 9 OGL seed statuses + the rage example = 3433; package 74: + 18 PF1e conditions = 3778 with the 327 of package 57; package 81: + Vulnerability = 3779; package 83 A11: Gramotnost' is offered in Ranniag only = 3778; package 84: + 5 organisations = 3783; package 85: + 103 = 3886; package 86: - 10 tower bonuses (of the class now) = 3876, package 87B: + 1 feat = 3877; package 87C: + 12 families and orders, 15 armors of Godbound; and Ranniag is named before Godbound; package 87D: + 10 groups + 34 weapons = 4067; package 88: + 45 = 4112; package 93: + 64 = 4176; package 95R: + 7, package 95: + 19 = 4202; queue task 40: + 336 statuses of spells, task 60: + 150 feats = 4688",
       (["All sources", "Core", "Pathfinder 1e", "Psionics (SRD 3.5)", "Ranniag", "Godbound"], "All types", 4688, 9, ["name"], 1))(_filters)

def pick(p, eid):
    p.select([getattr(r, "id", None) for r in p.rows].index(eid))
    QAPP.processEvents()


def _take():
    p = page("take")
    p.source.setCurrentIndex(p.source.findData("ranniag"))
    p.kind.setCurrentIndex(p.kind.findData("race_abilities"))
    QAPP.processEvents()
    n = sum(1 for r in p.rows if r is not None)          # package 102, B3: they stand under their races
    pick(p, "goddess_of_humanity")
    name = "%s (race: %s)" % tuple(p.table.item(p.table.currentRow(), list(p.cols).index(c)).text() for c in ("name", "race"))
    greyed = (p.buttons["buy"].isEnabled(), p.buttons["buy"].toolTip(), p.buttons["add"].isEnabled())
    r1 = p.act("add")
    pick(p, "goddess_of_humanity_buyout")
    r2 = p.act("buy")
    ch = p.session.character
    return n, name, greyed, r1.ok, r2.ok, [f.fid for f in ch.feats], ch.training


S.case("take", "decision 5: 109 race abilities (package 40: with the base parts) with their race; type 5 has no "
       "price (Buy greyed with the reason, Add on); Add it, then Buy the buy-out: training 2000 -> 1500",
       (109, "TYPE5 (race: MORDON)", (False, u"\u0411\u043e\u0433\u0438\u043d\u044f \u0447\u0435\u043b\u043e\u0432\u0435\u0447\u043d\u043e\u0441\u0442\u0438 has no price in training: Add only", True), True,
        True, ["goddess_of_humanity", "goddess_of_humanity_buyout"], 1500))(
    lambda: (lambda r: (r[0], r[1].replace(NAME5, "TYPE5").replace(MORDON, "MORDON")) + r[2:])(_take()))


def _shot():
    p = page("shot", "ru")
    p.block.win.set_setting("theme", "dark")
    p.source.setCurrentIndex(p.source.findData("ranniag"))
    p.kind.setCurrentIndex(p.kind.findData("race_abilities"))
    pick(p, "goddess_of_humanity")
    p.block.resize(900, 600)
    p.table.scrollTo(p.table.currentIndex())
    QAPP.processEvents()
    path = os.path.join(SHOTS, "catalog_dark.png")
    p.block.grab().save(path)
    return os.path.getsize(path) > 0


S.case("shot", "the catalog window with the two filters and Buy / Add (dark; the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
