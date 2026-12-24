"""Package 42 P5 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the tab "Spells" lists the
taken spells by circle (a title row per circle), the text on hover and under the table; Edit / Remove only in the
editor mode; Remove + undo. The catalog window: for the type spells two extra filters circle and class (from
catalog_schemas.json "filters"): circle 2 -> Fire dart only (the shipped samples: Light 0, Fire dart 2). Shot
tab_spells_dark.png.
Run: python Wp_claude/tests/ui/test_p42e.py"""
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
    print("test_p42e: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character, Spell, SpellUpgrade  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402
from wp.app import module_view
module_view.put("classic", module_view.ALL)    # package 86 F4: this suite counts every module
NL = chr(10)                # package 51: the spell hover has the cast lines after the text

S = Suite("test_p42e")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p42e_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
SPELLS = (Spell("bolt", "Bolt", 2, text="A bolt of fire", classes=("wizard",), upgrades=(SpellUpgrade("Range"),)),
          Spell("spark", "Spark", 0, text="A small spark"), Spell("ward", "Ward", 1, classes=("cleric",)))


def started(tag, lang="en"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character(training=2000, spells=SPELLS))
    w.character_changed()
    w.show()
    w.blocks["tabs"].select("spells")
    QAPP.processEvents()
    return s, w, w.blocks["tabs"].pages["spells"]


def cells(p):
    t = p.table
    return [t.item(r, 0).text().strip() for r in range(t.rowCount())]


def _tab():
    s, w, p = started("tab")
    rows = cells(p)
    p.select(rows.index("Bolt"))
    QAPP.processEvents()
    tip = p.table.item(rows.index("Bolt"), 0).toolTip().split(NL)[0]   # package 51: the cast numbers follow
    details = p.details.text()
    upgrades = p.table.item(rows.index("Bolt"), 6).text()   # package 54: name, actions, circle, school, cost, damage, upgrades
    hidden = p.buttons["remove_taken"].isVisible(), p.buttons["edit_record"].isVisible()
    w.actions["editor"].trigger()
    QAPP.processEvents()
    shown = p.buttons["remove_taken"].isVisible(), p.buttons["edit_record"].isVisible()
    p.select(cells(p).index("Bolt"))
    p.press("remove_taken")
    QAPP.processEvents()
    after = cells(p)
    s.undo()
    QAPP.processEvents()
    out = rows, tip, details, upgrades, hidden, shown, after, cells(p) == rows
    w.close()
    return out


S.case("tab", "Spells: rows by circle (Circle 0 Spark, Circle 1 Ward, Circle 2 Bolt); the text on hover and under the "
       "table; the upgrade Range (1); Edit / Remove only in the editor mode; Remove Bolt -> gone; undo -> back",
       (["Circle 0", "Spark", "Circle 1", "Ward", "Circle 2", "Bolt"], "A bolt of fire", "A bolt of fire", "Range (1)",
        (False, False), (True, True), ["Circle 0", "Spark", "Circle 1", "Ward"], True))(_tab)


def _catalog():
    s, w, _p = started("cat")
    p = open_page(w, "catalogs").page
    p.kind.setCurrentIndex(p.kind.findData("spells"))
    QAPP.processEvents()
    boxes = sorted(p.field_boxes)
    all_rows = p.table.rowCount()
    circle = p.field_boxes["circle"]
    values = [circle.itemData(i) for i in range(circle.count())]
    circle.setCurrentIndex(circle.findData("2"))
    QAPP.processEvents()
    ids = "fire_dart" in [r.id for r in p.rows] and all(r.id for r in p.rows)
    p.kind.setCurrentIndex(p.kind.findData("feats"))
    QAPP.processEvents()
    out = boxes, all_rows, values, ids, sorted(p.field_boxes)
    w.close()
    return out


# package 53: the shipped spell catalog = 2 samples + 2905 classic spells (circles 0-9)
S.case("catalog", "the type spells has the filters circle and class; circles All, 0-9; circle 2 shows fire_dart; "
       "another type (feats) has only the default module filter (package 46 P3)",
       (["circle", "classes", "module"], 3194, [""] + [str(c) for c in range(10)], True, ["module"]))(_catalog)


def _shot():
    s, w, p = started("shot", "ru")
    w.resize(1280, 800)
    w.choose_theme("dark")
    p.select(5)
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "tab_spells_dark.png")
    ok = bool(w.blocks["tabs"].grab().save(path, "PNG")) and os.path.getsize(path) > 0
    w.close()
    return ok


S.case("shot", "the Spells tab (dark; the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
