"""Package 53 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the spell list.
- the Spells tab of Klementin: the filters (circle, school, name search, known / all), the row buttons Cast / Edit /
  Upgrades, the hover card with the live cost;
- Cast on the row (Sleep): mana -1, balance -1, overload +2 (RULES/classes_magic.md); no mana: refused (package 54);
- Edit (play): the short form spells_own (range typed, saved); the editor mode opens the full form;
- Upgrades: the purchase dialog with the spell chosen, the price 50 (circle 1: 25 * 2) and the slots 0 -> 1 of 3;
- All (catalog): search "Fireball" -> one row, circle 3; Buy (the price 20 + 10 * 9 = 110 / 2 = 55 - 2 = 53 for
  Klementin); Add only in the editor mode;
- the screenshot tab_spells_list_dark.png (dark only, owner package 39).
Run: python Wp_claude/tests/ui/test_p53.py"""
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
    from PySide6.QtWidgets import QApplication, QPushButton
except ImportError:
    print("test_p53: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app import module_view  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p53")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p53_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def klementin(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    w.blocks["tabs"].select("spells")
    QAPP.processEvents()
    return s, w, w.blocks["tabs"].pages["spells"]


def row_of(p, rid):
    return [r[0] for r in p.rows].index(rid)


def row_button(p, rid, key):
    """Package 54 (owner decision 3): the row has Cast / Metamagic next to the name; Edit / Upgrades are the bottom
    buttons of the selected row."""
    if key not in ("cast", "metamagic"):
        p.select(row_of(p, rid))
        return p.buttons[key]
    box = p.table.cellWidget(row_of(p, rid), 1)
    text = p._tr("tabs_page.spells." + key)
    return next(b for b in box.findChildren(QPushButton) if b.text() == text)


def _list():
    s, w, p = klementin("list")
    s.dispatch("start_combat")             # the overload is counted in a fight only (package 99)
    QAPP.processEvents()
    known = len([r for r in p.rows if r[0]])
    tip = p.table.item(row_of(p, "sleep"), 0).toolTip()
    cost = p.table.item(row_of(p, "sleep"), 4).text()
    p.circle.setCurrentIndex(p.circle.findData("0"))
    QAPP.processEvents()
    zero = len([r for r in p.rows if r[0]])
    p.circle.setCurrentIndex(0)
    p.search.setText("sle")
    QAPP.processEvents()
    found = [r[0] for r in p.rows if r[0]]
    w.close()
    return known, "\u0421\u043f\u0430\u0441\u0431\u0440\u043e\u0441\u043e\u043a" in tip or "\u043c\u0430\u043d\u0430" in cost, cost, zero, found


# Klementin: 21 spells, 7 of circle 0; the cost of Sleep: mana 1, balance 1, overload 2
S.case("list", "the known list: 21 spells, circle filter 0 -> 7, search 'sle' -> Sleep; the live cost on the row",
       (21, True, "\u043c\u0430\u043d\u0430 1, \u044d\u043d\u0435\u0440\u0433\u0438\u044f 1, \u043f\u0435\u0440\u0435\u0433\u0440"
        "\u0443\u0437\u043a\u0430 2", 7, ["sleep"]))(_list)


def _cast():
    s, w, p = klementin("cast")
    s.dispatch("start_combat")
    QAPP.processEvents()
    ch = s.character
    row_button(p, "sleep", "cast").click()
    QAPP.processEvents()
    a = s.character
    s.dispatch("set_value", resource="mana", value=0)
    QAPP.processEvents()
    row_button(p, "sleep", "cast").click()
    QAPP.processEvents()
    b = s.character
    warned = any("\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u043c\u0430\u043d\u044b" in m
                 for m in w.messages)
    w.close()
    return (ch.mana.current - a.mana.current, ch.balance_current - a.balance_current, a.overload - ch.overload,
            b.mana.current, b.overload - a.overload, warned)


# package 54 (owner decision 2): with 0 mana the cast is refused ("Ne hvataet many"), nothing spent
S.case("cast", "Cast on the row (Sleep): mana -1, balance -1, overload +2; with 0 mana: refused, mana 0, overload +0, "
       "the message", (1, 1, 2, 0, 0, True))(_cast)


def _edit():
    s, w, p = klementin("edit")
    row_button(p, "sleep", "edit_spell").click()
    dlg = w.form_dialog
    play_form = dlg.form
    dlg.set_text("range", "30 ft.")
    dlg.save()
    QAPP.processEvents()
    rng = next(x for x in s.character.spells if x.spid == "sleep").range
    tip = p.table.item(row_of(p, "sleep"), 0).toolTip()
    w.actions["editor"].trigger()
    QAPP.processEvents()
    p.select(row_of(p, "sleep"))
    p.buttons["edit_spell"].click()
    full = w.form_dialog.form
    w.close()
    return play_form, rng, "30 ft." in tip, full


S.case("edit", "Edit in play: the short form spells_own, range saved and shown on hover; the editor mode: full form",
       ("spells_own", "30 ft.", True, "spells"))(_edit)


def _upgrades():
    s, w, p = klementin("upg")
    s.dispatch("edit_sheet", training=200)
    QAPP.processEvents()
    row_button(p, "sleep", "upgrades").click()
    dlg = w.form_dialog
    chosen = dlg.raws()["spid"]
    dlg.set_text("name", "Range")
    QAPP.processEvents()
    preview = dlg.offer_label.text()
    dlg.save()
    QAPP.processEvents()
    sp = next(x for x in s.character.spells if x.spid == "sleep")
    up = p.table.item(row_of(p, "sleep"), 6).text()       # package 54: the damage column before the upgrades
    paid = 200 - s.character.training
    w.close()
    return chosen, "50" in preview and "1 \u0438\u0437 3" in preview, [(u.name, u.slots) for u in sp.upgrades], \
        paid, up


S.case("upgrades", "Upgrades on the row: the spell chosen, price 50 and slots 0 -> 1 of 3 shown before; bought",
       ("sleep", True, [("Range", 1)], 50, "Range (1)"))(_upgrades)


def _catalog():
    module_view.put("ranniag", module_view.ALL)     # package 86 F4: psionic powers are of another module
    s, w, p = klementin("cat")
    s.dispatch("edit_sheet", training=200)
    p.mode.setCurrentIndex(p.mode.findData("all"))
    QAPP.processEvents()
    total = len(p.rows)
    p.search.setText("fireball")
    QAPP.processEvents()
    rows = [(r[0], r[1]) for r in p.rows]
    add_play = p.buttons["add"].isVisible()
    p.select(row_of(p, "fireball"))
    p.buttons["buy"].click()
    p.circle_dialog.accept()                # package 54: the circle picker (default = the catalog circle 3)
    QAPP.processEvents()
    sp = s.character.spells[-1]
    w.actions["editor"].trigger()
    QAPP.processEvents()
    add_editor = p.buttons["add"].isVisible()
    w.close()
    return total, rows, add_play, (sp.name, sp.circle, sp.cost, sp.source), add_editor


# Fireball circle 3: (20 + 90) // 2 = 55 (Klementin has the book) - 2 (familiar) = 53
S.case("catalog", "All: 2907 spells (package 57: + 287 psionic powers = 3194); search fireball -> 3 rows (Fireball 3, Controlled 4, Delayed Blast 7); Buy 53; "
       "Add only in the editor mode",
       (3194, [("fireball", 3), ("controlled_fireball", 4), ("delayed_blast_fireball", 7)], False, ("Fireball", 3, 53, "catalog:fireball"), True))(_catalog)


def _shot():
    s, w, p = klementin("shot")
    w.resize(1280, 800)
    w.show()
    w.choose_theme("dark")
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    path = os.path.join(SHOTS, "tab_spells_list_dark.png")
    ok = bool(w.blocks["tabs"].grab().save(path, "PNG")) and os.path.getsize(path) > 0
    w.close()
    return ok


S.case("shot", "the Spells list tab (dark; the owner looks at it)", True)(_shot)

if __name__ == "__main__":
    sys.exit(S.run())
