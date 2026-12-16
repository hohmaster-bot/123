"""Package 54 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): class magic and metamagic.
- the Class tab of Klementin (Volshebnik 1): "\u041c\u0430\u043a\u0441\u0438\u043c\u0430\u043b\u044c\u043d\u044b\u0439 \u043a\u0440\u0443\u0433: 1 (\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a: \u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a, \u0442\u0430\u0431\u043b\u0438\u0446\u0430 \u043a\u043b\u0430\u0441\u0441\u0430)" and the class
  mana 2 from the class table;
- "\u041c\u0430\u0433\u0438\u044f \u043a\u043b\u0430\u0441\u0441\u0430...": progression \u041e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a + mana by hand 7 -> the tab shows "\u0432\u0440\u0443\u0447\u043d\u0443\u044e" and the mana 7; level 5 of the
  Otstupnik table = circle 2;
- "\u0421\u0432\u043e\u0439 \u043a\u043b\u0430\u0441\u0441...": a class made by hand on the tab;
- the Spells tab: no "\u041c\u0435\u0442\u0430\u043c\u0430\u0433\u0438\u044f" button without a metamagic feat; with Empower it is next to "\u041f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438"; its menu
  hover computes the cast (level 5: Sleep circle 3, mana 5); the choice casts (mana 8 -> 3);
- Fireball taken at circle 3 shows its damage "5d6 \u043e\u0433\u043e\u043d\u044c" at level 5;
- the screenshots tab_class_magic_dark.png, tab_spells_metamagic_dark.png (dark only, owner package 39).
Run: python Wp_claude/tests/ui/test_p54.py"""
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
    print("test_p54: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p54")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p54_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
FEATS = {e["id"]: e for e in cs.load_shipped("feats").entries}
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}


def klementin(tag, tab):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    w.blocks["tabs"].select(tab)
    QAPP.processEvents()
    return s, w, w.blocks["tabs"].pages[tab]


def _class_tab():
    s, w, p = klementin("class", "class")
    text = p.summary.text()
    w.close()
    return ("\u041c\u0430\u043a\u0441\u0438\u043c\u0430\u043b\u044c\u043d\u044b\u0439 \u043a\u0440\u0443\u0433: 1 (\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a: \u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a, \u0442\u0430\u0431\u043b\u0438\u0446\u0430 \u043a\u043b\u0430\u0441\u0441\u0430)" in text,
            "\u041c\u0430\u043d\u0430 \u043a\u043b\u0430\u0441\u0441\u0430: 2 (\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a: \u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a, \u0442\u0430\u0431\u043b\u0438\u0446\u0430 \u043a\u043b\u0430\u0441\u0441\u0430)" in text)


S.case("class-tab", "Klementin: max circle 1 and class mana 2 with the source '\u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a, \u0442\u0430\u0431\u043b\u0438\u0446\u0430 \u043a\u043b\u0430\u0441\u0441\u0430'",
       (True, True))(_class_tab)


def _class_magic():
    s, w, p = klementin("magic", "class")
    dlg = p.act("class_magic")
    dlg.progression.setCurrentIndex(dlg.progression.findData("otstupnik"))
    dlg.mana_mode.setCurrentIndex(dlg.mana_mode.findData("manual"))
    dlg.mana.setValue(7)
    dlg.accept()
    QAPP.processEvents()
    s.dispatch("edit_sheet", level=5)
    QAPP.processEvents()
    text = p.summary.text()
    os.makedirs(SHOTS, exist_ok=True)
    w.resize(1280, 800)
    w.choose_theme("dark")
    shot = p.act("class_magic")
    shot.show()
    QAPP.processEvents()
    ok = bool(shot.grab().save(os.path.join(SHOTS, "tab_class_magic_dark.png"), "PNG"))
    shot.reject()
    w.close()
    return ("\u041c\u0430\u043d\u0430 \u043a\u043b\u0430\u0441\u0441\u0430: 7 (\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a: \u0432\u0440\u0443\u0447\u043d\u0443\u044e)" in text,
            "\u041c\u0430\u043a\u0441\u0438\u043c\u0430\u043b\u044c\u043d\u044b\u0439 \u043a\u0440\u0443\u0433: 2 (\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a: \u043f\u0440\u043e\u0433\u0440\u0435\u0441\u0441\u0438\u044f: \u041e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a)" in text, ok)


S.case("class-magic", "\u041c\u0430\u0433\u0438\u044f \u043a\u043b\u0430\u0441\u0441\u0430: \u041e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a + mana by hand 7 -> '\u0432\u0440\u0443\u0447\u043d\u0443\u044e', level 5 circle 2 (\u041e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a table)",
       (True, True, True))(_class_magic)


def _own_class():
    s, w, p = klementin("own", "class")
    dlg = p.act("own_class")
    dlg.setTextValue("\u041c\u043e\u0439 \u043e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a")
    dlg.accept()
    QAPP.processEvents()
    ci = s.character.class_info
    text = p.summary.text()
    w.close()
    return ci.cid, ci.name, "\u041c\u043e\u0439 \u043e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a" in text


S.case("own-class", "\u0421\u0432\u043e\u0439 \u043a\u043b\u0430\u0441\u0441...: a class record made by hand", ("own_class", "\u041c\u043e\u0439 \u043e\u0442\u0441\u0442\u0443\u043f\u043d\u0438\u043a", True))(_own_class)


def row_texts(p, rid):
    i = [r[0] for r in p.rows].index(rid)
    box = p.table.cellWidget(i, 1)
    return [b.text() for b in box.findChildren(QPushButton)], i


def _metamagic():
    s, w, p = klementin("meta", "spells")
    before, _ = row_texts(p, "sleep")
    s.dispatch("edit_sheet", level=5)
    s.dispatch("catalog_add", kind="feats", entry=FEATS["empower_spell"])
    QAPP.processEvents()
    after, i = row_texts(p, "sleep")
    p.select(i)
    menu = p.act("metamagic")
    acts = menu.actions()
    tip = acts[0].toolTip()
    mana = s.character.mana.current
    acts[0].trigger()
    QAPP.processEvents()
    spent = mana - s.character.mana.current
    w.resize(1280, 800)
    w.choose_theme("dark")
    QAPP.processEvents()
    ok = bool(w.blocks["tabs"].grab().save(os.path.join(SHOTS, "tab_spells_metamagic_dark.png"), "PNG"))
    w.close()
    return before, after, len(acts), "\u041a\u0440\u0443\u0433 \u0437\u0430\u043a\u043b\u0438\u043d\u0430\u043d\u0438\u044f: 3" in tip or "\u043a\u0440\u0443\u0433 3" in tip.lower(), "\u041c\u0430\u043d\u0430 \u22125" in tip, spent, ok


S.case("metamagic", "no feat: only '\u041f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438'; with Empower: '\u041f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438', '\u041c\u0435\u0442\u0430\u043c\u0430\u0433\u0438\u044f'; the hover: circle 3, mana 5; "
       "the choice casts and spends 5 (Statuses on both: package 72, the block of the catalog spell of this name)",
       (["\u041f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438", "\u0421\u0442\u0430\u0442\u0443\u0441\u044b"], ["\u041f\u0440\u043e\u0438\u0437\u043d\u0435\u0441\u0442\u0438", "\u041c\u0435\u0442\u0430\u043c\u0430\u0433\u0438\u044f", "\u0421\u0442\u0430\u0442\u0443\u0441\u044b"], 1, True, True, 5, True))(_metamagic)


def _damage():
    s, w, p = klementin("dmg", "spells")
    s.dispatch("edit_sheet", level=5)
    s.dispatch("catalog_add", kind="spells", entry=SPELLS["fireball"], circle=3)
    QAPP.processEvents()
    i = [r[0] for r in p.rows].index(s.character.spells[-1].spid)
    cell = p.table.item(i, 5).text()
    w.close()
    return cell


S.case("damage", "Fireball at level 5: the damage column '5d6 \u043e\u0433\u043e\u043d\u044c'", "5d6 \u043e\u0433\u043e\u043d\u044c")(_damage)

if __name__ == "__main__":
    sys.exit(S.run())
