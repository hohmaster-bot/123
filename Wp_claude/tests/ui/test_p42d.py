"""Package 42 P4 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the catalog window takes
weapons, armor and spells (Q304): Add is open, Buy greyed with "no price" for a weapon; Buy of a spell pays its price;
classes and weapon groups stay greyed. Hero: training 2000; Light (circle 0) = 20 (training.md).
Run: python Wp_claude/tests/ui/test_p42d.py"""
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
    print("test_p42d: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p42d")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p42d_")


def page(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    return open_page(w, "catalogs").page


def pick(p, kind, eid):
    p.kind.setCurrentIndex(p.kind.findData(kind))
    QAPP.processEvents()
    p.select([getattr(r, "id", None) for r in p.rows].index(eid))
    QAPP.processEvents()
    return p.buttons["buy"].isEnabled(), p.buttons["add"].isEnabled()


def _take():
    p = page("take")
    club = pick(p, "weapons", "club")
    tip = p.buttons["buy"].toolTip()               # the price and what the character has
    r1 = p.act("add")
    armor = pick(p, "armor_shields", "leather_armor")
    r2 = p.act("add")
    light = pick(p, "spells", "light")
    r3 = p.act("buy")
    ch = p.session.character
    groups = pick(p, "weapon_groups", "contact")
    classes = pick(p, "classes", "sample_fighter")
    return (club, "you have 0" in tip, r1.ok, armor, r2.ok, light, r3.ok, [i.source for i in ch.items[-2:]],
            [s.name for s in ch.spells], ch.training, groups, classes)


S.case("take", "package 69: a weapon with a money price (the club: 0) is bought for money, here Added; leather armor: the number of its price (package 70), Add; Light Buy 20 -> 1980; the items "
       "and the spell on the sheet; a weapon group by Add, no Buy (package 78); package 45: a class Add on / Buy greyed (no price)",
       ((True, True), True, True, (True, True), True, (True, True), True,
        ["catalog:club", "catalog:leather_armor"], ["Light"], 1980, (False, True), (False, True)))(_take)

if __name__ == "__main__":
    sys.exit(S.run())
