"""Package 40 P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decisions 3, 4. The
catalog window has a separate tab "Ready packs": the packs in sections by pack kind (Races: 12 race packs), each with
its entries and price; Add takes the whole pack free and sets the race name; the Race tab then lists the abilities
under the race. Numbers by hand: Mordon pack 11 entries, price 0. Shot catalog_packs_dark.png (dark only).
Run: python Wp_claude/tests/ui/test_p40b.py"""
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
    print("test_p40b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app import module_view  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p40b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p40b_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
MORDON = "\u041c\u043e\u0440\u0434\u043e\u043d"


def page(tag, lang="en"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", lang)
    s.new("Hero", Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    module_view.put("classic", module_view.ALL)     # package 86 F4: the packs of every module
    p = open_page(w, "catalogs").page
    p.show_packs()
    QAPP.processEvents()
    return s, w, p


def pick(p, eid):
    p.select([getattr(r, "id", None) for r in p.rows].index(eid))
    QAPP.processEvents()


def _packs():
    s, w, p = page("packs")
    first = [p.table.item(0, c).text() for c in range(2)]
    n = sum(1 for r in p.rows if r is not None)
    pick(p, "mordon")
    info = p.table.item(p.table.currentRow(), 1).text()
    enabled = p.buttons["add"].isEnabled(), p.buttons["buy"].isEnabled(), p.buttons["effects"].isVisible()
    r = p.act("add")
    ch = s.character
    w.blocks["tabs"].select("race")
    QAPP.processEvents()
    race = w.blocks["tabs"].pages["race"]
    return (first, n, info, enabled, r.ok, ch.race_name == MORDON, len(ch.feats), ch.training,
            race.table.item(0, 0).text() == MORDON, race.table.rowCount())


# 12 race packs under one section title "Races"; package 45: the 4 class level packs come first under "Class levels"
# (the sections sort by the pack kind: class_level < class_option < race), 12 + 4 + 26 + 12 = 54 packs (package 46; package 49: the professionalism packs); Mordon 11 entries, price 0; Add -> 11 abilities, training 2000;
# the Race tab: the title row Mordon + 11 abilities = 12 rows
S.case("packs-tab", "package 89B: + 7 of the Mekhanik = 61; decision 3: the tab Ready packs: sections Class levels (first), Class options and Races, 54 packs; Mordon '11 entries; price 0'; Add and "
       "Buy on, no Effects; Add -> race name Mordon, 11 abilities, training 2000; the Race tab groups them",
       (["Class levels", ""], 74, "11 entries; price 0", (True, True, False), True, True, 11, 2000, True, 12))(_packs)


def _new_file():
    s, w, p = page("newfile")
    p.show_packs(False)
    off = p.buttons["new_file"].isEnabled()
    p.kind.setCurrentIndex(p.kind.findData("items"))
    QAPP.processEvents()
    w.answer_text = "Vasya"
    r = p.act("new_file")
    return off, r.ok, [p.source.itemText(i) for i in range(p.source.count())][-1]


S.case("new-file", "decision 6 (P5): New file... is off for All types; for Items it asks the label: 'Vasya' -> a new "
       "file, its label in the source filter", (False, True, "Vasya"))(_new_file)


def _shot():
    s, w, p = page("shot", "ru")
    w.set_setting("theme", "dark")
    pick(p, "mordon")
    p.block.resize(900, 600)
    QAPP.processEvents()
    path = os.path.join(SHOTS, "catalog_packs_dark.png")
    p.block.grab().save(path)
    return os.path.getsize(path) > 0


S.case("shot", "the ready packs tab of the catalog window (dark; the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
