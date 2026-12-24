"""Package 42 P3 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the Training tab has a button
per structured purchase (normal play, no editor mode); a button greyed by its dry run shows the refusal on hover; the
purchase dialog shows the price of the current inputs and greys Buy with the refusal; Buy pays the hand price.
Hero: level 1, training 2000, attention 0. Learn a spell circle 2 = 20 + 10 * 4 = 60 (2000 -> 1940).
Run: python Wp_claude/tests/ui/test_p42c.py"""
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
    print("test_p42c: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

from wp.app.session import Session  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p42c")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p42c_")


def started(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "en")
    s.new("Hero", Character(training=2000, attention=0))
    w.character_changed()
    w.show()
    w.blocks["tabs"].select("training")
    QAPP.processEvents()
    return s, w


def _buttons():
    s, w = started("buttons")
    t = w.blocks["tabs"]
    spell = t.pages["training"].catalog.buttons["purchase:learn_spell"]      # package 86: a row of the one table
    said = spell.isEnabled(), spell.toolTip() == w.tr("purchase.choose_in_dialog")
    down = t.tab_page("downtime")                        # package 86: the attention ways stand in "Downtime"
    down.show_data(down._tr, s)
    att = down.rows_table.buttons["attention_con"]
    out = ("attention_con" in down.rows_table.keys, att.isEnabled(), "attention" in down.rows_table.texts["attention_con"].text().lower()) + said
    w.close()
    return out


S.case("buttons", "normal play: the buttons are shown; no attention -> greyed, the refusal on hover; a spell needs a "
       "name -> open, 'choose in the purchase window'", (True, False, True, True, True))(_buttons)


def _dialog():
    s, w = started("dialog")
    d = w.blocks["tabs"].pages["training"].open_window("learn_spell")
    empty = d.save_button.isEnabled()
    d.set_text("name", "Bolt")
    d.set_text("circle", "2")
    QAPP.processEvents()
    shown = d.offer_label.text()
    ok = d.save()
    QAPP.processEvents()
    out = empty, shown, ok, s.character.training, [x.name for x in s.character.spells]
    w.close()
    return out


S.case("dialog", "the spell dialog: without a name Buy is greyed; Bolt circle 2 -> 'training -60'; Buy -> 1940",
       (False, "training \u221260", True, 1940, ["Bolt"]))(_dialog)

if __name__ == "__main__":
    sys.exit(S.run())
