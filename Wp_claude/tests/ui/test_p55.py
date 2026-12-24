"""Package 55 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0).
- the Training tab: the catalog trainings of every purchase; the search "\u0440\u0435\u0430\u043a\u0446" finds "+1 \u0440\u0435\u0430\u043a\u0446\u0438\u044f" with the price of
  the command (200 x 2 = 400); Buy opens the purchase window of THE SAME command; Buy there: reactions 2, training
  1000 -> 600; the hover names the rule formula; the screenshot tab_training_catalog_dark.png;
- the Inventory: an item needing qualification 2: the hover "\u043a\u0443\u043f\u043b\u0435\u043d\u043e 0 \u0438\u0437 2" and the next level 50; the button
  "\u041a\u0432\u0430\u043b\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f +1": level 1, training 1000 -> 950; the screenshot inventory_item_hover_dark.png (the hover);
- \u041c\u0430\u0433\u0438\u044f \u043a\u043b\u0430\u0441\u0441\u0430 of an own class offers only "\u0432\u0440\u0443\u0447\u043d\u0443\u044e" and "\u043d\u0435\u0442";
- \u0414\u043e\u0436\u0434\u044c \u043c\u0430\u0433\u0438\u0438 (Klementin, circle 1): the hover "\u043a\u0440\u0443\u0433 1 + \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0438"; the button asks the number (2):
  "\u043a\u0440\u0443\u0433 1 + \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0438 2 = 3".
Run: python Wp_claude/tests/ui/test_p55.py"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication, QLabel
except ImportError:
    print("test_p55: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p55")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p55_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
ABILITIES = {e["id"]: e for e in cs.load_shipped("class_abilities").entries}
HOVER_WIDTH = 640                      # the hover picture width (a picture size, not a rule)
REACTION = "+1 \u0440\u0435\u0430\u043a\u0446\u0438\u044f"


def klementin(tag, tab, training=1000):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    s.dispatch("edit_sheet", training=training)
    w.show()
    w.blocks["tabs"].select(tab)
    QAPP.processEvents()
    return s, w, w.blocks["tabs"].pages[tab]


def _training():
    s, w, p = klementin("training", "training")
    p.search.setText("\u0440\u0435\u0430\u043a\u0446")
    QAPP.processEvents()
    i = [r[0] for r in p.cat_rows].index("purchase:buy_reaction")     # package 86: the purchase is the row itself
    price = int(p.cat_rows[i][3])
    tip = p.catalog.item(i, 0).toolTip()
    p.catalog.selectRow(i)
    title = p.cat_rows[i][1]
    p.buy()
    QAPP.processEvents()
    after = (s.character.reactions, s.character.training)
    p.search.setText("")
    w.resize(1280, 1000)
    w.choose_theme("dark")
    p.expand_button.click()                # the tab over the whole window: the catalog list is readable
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    ok = bool(w.grab().save(os.path.join(SHOTS, "tab_training_catalog_dark.png"), "PNG"))
    total = len(p.cat_rows)
    w.close()
    return price, "200 \u00d7 \u043d\u043e\u0432\u043e\u0435 \u0447\u0438\u0441\u043b\u043e \u0440\u0435\u0430\u043a\u0446\u0438\u0439" in tip, title, after, total >= 23, ok


S.case("training-catalog", "search finds the reaction row (price 400, the rule on hover); Buy buys it; "
       "reactions 2, training 600; every purchase listed; the dark screenshot",
       (400, True, "\u0420\u0435\u0430\u043a\u0446\u0438\u044f +1", (2, 600), True, True))(_training)


def _qualify():
    s, w, p = klementin("qualify", "inventory")
    s.dispatch("add_entry", collection="items", record=Item(iid="", name="Kol'co", slot="fingers", qualification_n=2))
    QAPP.processEvents()
    iid = s.character.items[-1].iid
    r = [x[0] for x in p.rows].index(iid)
    tip = p.table.item(r, 0).toolTip()
    p.table.selectRow(r)
    QAPP.processEvents()
    on = p.buttons["qualify"].isEnabled()
    p.act("qualify")
    QAPP.processEvents()
    level = s.character.item(iid).qualification_bought
    training = s.character.training
    w.resize(1280, 800)
    w.choose_theme("dark")
    QAPP.processEvents()
    r = [x[0] for x in p.rows].index(iid)
    lab = QLabel(p.table.item(r, 0).toolTip())     # the hover as the player sees it (a tooltip cannot be grabbed)
    lab.setFont(w.font())
    lab.setStyleSheet("background: #1e1f22; color: #e6e6e6; padding: 8px; border: 1px solid #555;")
    lab.setMinimumWidth(HOVER_WIDTH)
    lab.adjustSize()
    ok = bool(lab.grab().save(os.path.join(SHOTS, "inventory_item_hover_dark.png"), "PNG"))
    w.close()
    return ("\u043a\u0443\u043f\u043b\u0435\u043d\u043e 0 \u0438\u0437 2" in tip, "(1): 50" in tip, on, level, training, ok)


S.case("qualify", "the hover: bought 0 of 2, next level 50; '\u041a\u0432\u0430\u043b\u0438\u0444\u0438\u043a\u0430\u0446\u0438\u044f +1' -> level 1, 1000 -> 950; the hover "
       "screenshot", (True, True, True, 1, 950, True))(_qualify)


def _own_mana():
    s, w, p = klementin("own", "class")
    s.dispatch("set_own_class", name="Moj")
    QAPP.processEvents()
    dlg = p.act("class_magic")
    modes = [dlg.mana_mode.itemData(i) for i in range(dlg.mana_mode.count())]
    dlg.reject()
    text = p.summary.text()
    w.close()
    return modes, "\u043d\u0435\u0442 \u043c\u0430\u043d\u044b \u043a\u043b\u0430\u0441\u0441\u0430" in text


S.case("own-mana", "an own class: the mana by hand or none only; the tab says 'no class mana'",
       (["manual", "none"], True))(_own_mana)


def _rain():
    s, w, _p = klementin("rain", "class")
    s.dispatch("catalog_add", kind="class_abilities", entry=ABILITIES["volsh_school_evocation_2"])
    QAPP.processEvents()
    b = w.blocks["reminders"].active_buttons[("volsh_school_evocation_2", "drop_mark")]
    tip = b.toolTip()
    w.answer_int = 2
    b.click()
    QAPP.processEvents()
    msg = w.blocks["reminders"].message.text()
    w.close()
    return ("\u043a\u0440\u0443\u0433 1 + \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0438 \u0446\u0435\u043b\u0438" in tip,
            "\u043a\u0440\u0443\u0433 1 + \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0438 2 = 3" in msg)


S.case("rain", "\u0414\u043e\u0436\u0434\u044c \u043c\u0430\u0433\u0438\u0438: hover '\u043a\u0440\u0443\u0433 1 + \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0438 \u0446\u0435\u043b\u0438'; pressed with 2: '\u043a\u0440\u0443\u0433 1 + \u0443\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u0438 2 = 3'",
       (True, True))(_rain)

if __name__ == "__main__":
    sys.exit(S.run())
