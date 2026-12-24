"""Package 41 P5 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): owner decision 1. The
Training tab has the purchases row (normal play, also outside the editor mode): the price of the choice, Buy greyed
with the refusal on hover. Prices by hand from training.md: stat +1 = 150, a reaction 1 -> 2 = 400.
Run: python Wp_claude/tests/ui/test_p41e.py"""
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
    print("test_p41e: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p41e")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p41e_")


def started(tag, training):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=training))
    w.character_changed()
    w.blocks["tabs"].select("training")
    QAPP.processEvents()
    return s, w, w.blocks["tabs"].pages["training"]


def price_of(page, pid):
    return next(r[3] for r in page.cat_rows if r[0] == "purchase:" + pid)     # package 86: the rows of one table


def button_of(page, pid):
    return page.catalog.buttons["purchase:" + pid]


def _buy():
    s, w, p = started("buy", 2000)
    p.purchases.choose("buy_ability", "dex")
    shown = price_of(p, "buy_ability"), button_of(p, "buy_ability").isEnabled(), s.editor_mode
    p.purchases.buy()
    p.purchases.choose("buy_reaction")
    price = price_of(p, "buy_reaction")
    p.purchases.buy()
    return shown, s.character.abilities["dex"].base, price, s.character.training


S.case("buy", "decision 1: outside the editor mode: Dex +1 'price 150' -> Dex 11; a reaction 'price 400'; training "
       "2000 - 150 - 400 = 1450", (("150", True, False), 11, "400", 1450))(_buy)


def _poor():
    s, w, p = started("poor", 100)
    p.purchases.choose("buy_ability", "str")
    b = button_of(p, "buy_ability")
    return b.isEnabled(), b.toolTip() != "", s.character.training


S.case("poor", "decision 1: not enough points -> Buy greyed with the reason on hover", (False, True, 100))(_poor)

if __name__ == "__main__":
    sys.exit(S.run())
