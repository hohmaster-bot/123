"""Package 43 P4 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the Inventory tab shows the
qualification abilities of an item on hover (owner decision 3: the text is ALWAYS visible; a level not reached says
"needs qualification N" in the muted colour); the Training tab buys the NEXT level (50 training a level).
Hero: training 1000; a sword in the hands with level 1 "Focus" and level 2 "Damage +2".
Run: python Wp_claude/tests/ui/test_p43d.py"""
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
    print("test_p43d: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.model.class_types import QualificationAbility  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p43d")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p43d_")
SWORD = Item("sw", "sword", kind="weapon", hands=1, in_hands=True, hand="right", qualification_abilities=(
    QualificationAbility("focus", "Focus", (Effect("attack", 1),), 1),
    QualificationAbility("dmg", "Damage +2", (Effect("damage", 2),), 2)))


def window(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=1000, items=(SWORD,)))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _hover():
    s, w = window("hover")
    w.blocks["tabs"].select("training")
    QAPP.processEvents()
    train = w.blocks["combat"].pages["training"]
    train.select(0)
    r = train.act("qualify")
    w.blocks["tabs"].select("doll")           # package 69: a thing in the hands is a tile of the Doll tab
    QAPP.processEvents()
    doll = w.blocks["combat"].pages["doll"]
    tip = doll.tiles[next(e for e, iid in doll.rows if iid == "sw")].toolTip()
    return (r.ok, s.character.training, "Qualification 1: Focus" in tip, "needs qualification 2" in tip,
            "Qualification 2: Damage +2" in tip, "<span" in tip)


S.case("hover", "decision 3: level 1 bought from the Training tab (1000 -> 950); the hover shows both texts, level 2 "
       "muted with 'needs qualification 2'", (True, 950, True, True, True, True))(_hover)

if __name__ == "__main__":
    sys.exit(S.run())
