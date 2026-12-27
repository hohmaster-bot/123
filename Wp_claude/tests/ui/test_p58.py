"""Package 58 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0). Klementin (make_clementine).
- P1 pressure (GP20): the combat tab shows the pressure row only in combat; +1 / +1 / +1 -> scale +3, bonus +1
  (trunc 3 / 2); -1 -> +2; "Zadat'" 7 -> 7, "My pobezhdaem!"; 12 -> 10 with the warning (the scale is -10..10);
  the hover names the bonus and the rolls; out of combat the command refuses (morale_out_of_combat); the end of combat
  sets 0. Screenshot combat_pressure_dark.png.
- P2 injuries (GP21): "Travma vylechena" removes the selected injury by remove_injury (no OT returned or spent); its
  hover names the healing rating; a permanent one warns; "Vzyat' travmu" at OT 0 says "Ne khvataet OT".
  Screenshot injuries_tab_dark.png.
Run: python Wp_claude/tests/ui/test_p58.py"""
import os
import shutil
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
from _runner import Suite  # noqa: E402

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
FONTS = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
if os.path.isdir(FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTS)
try:
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p58: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p58")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p58_")
SHOTS = os.path.join(HERE, "..", "ui_shots")
WINNING = "\u041c\u044b \u043f\u043e\u0431\u0435\u0436\u0434\u0430\u0435\u043c!"
NO_OT = "\u041d\u0435 \u0445\u0432\u0430\u0442\u0430\u0435\u0442 \u041e\u0422"
HEALED = "\u0422\u0440\u0430\u0432\u043c\u0430 \u0432\u044b\u043b\u0435\u0447\u0435\u043d\u0430"


def klementin(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    QAPP.processEvents()
    return s, w


def combat(w):
    b = w.blocks["combat"]
    QAPP.processEvents()
    return b


def shot(widget, name, size=(560, 520)):
    widget.resize(*size)
    QAPP.processEvents()
    os.makedirs(SHOTS, exist_ok=True)
    return bool(widget.grab().save(os.path.join(SHOTS, name), "PNG"))


# ------------------------------------------------------------------ P1 pressure
def _pressure():
    s, w = klementin("pressure")
    b = combat(w)
    hidden = b.pressure.isVisible()
    out_reason = s.dispatch("set_morale", delta=1).reason
    b.press("combat")
    QAPP.processEvents()
    shown = b.pressure.isVisible()
    for _ in range(3):
        b.pressure.buttons["plus"].click()
    three = (s.character.morale_scale, b.pressure.data["bonus"], b.pressure.label.text())
    b.pressure.buttons["minus"].click()
    two = (s.character.morale_scale, b.pressure.data["bonus"])
    w.answer_int = 7
    b.pressure.buttons["set"].click()
    QAPP.processEvents()
    seven = (s.character.morale_scale, b.pressure.data["bonus"], b.pressure.mood.text())
    tip = b.pressure.label.toolTip()
    pic = shot(b, "combat_pressure_dark.png")
    w.answer_int = 12
    b.pressure.buttons["set"].click()
    ten = (s.character.morale_scale, "\u043e\u0433\u0440\u0430\u043d\u0438\u0447\u0435\u043d\u0430" in b.message.text())
    b.press("combat")
    QAPP.processEvents()
    end = (s.character.morale_scale, b.pressure.isVisible())
    return (hidden, out_reason, shown, three[:2], "+3" in three[2], two, seven, "+3" in tip and
            "\u0438\u043d\u0438\u0446\u0438\u0430\u0442\u0438\u0432\u0430" in tip, ten, end, pic)


S.case("pressure", "GP20: the pressure row only in combat; +1 x3 = 3 (bonus +1); -1 = 2 (+1); set 7 (bonus +3, "
       "'My pobezhdaem!'); 12 -> 10 with the warning; refused out of combat; end of combat = 0, hidden",
       (False, "morale_out_of_combat", True, (3, 1), True, (2, 1), (7, 3, WINNING), True, (10, True), (0, False),
        True))(_pressure)


# ------------------------------------------------------------------ P2 injuries
def klementin_hurt(tag, trauma):
    """Klementin with OT `trauma` and a permanent injury "Shram" (the file written before it is opened)."""
    from wp.core.injuries import Injury
    from wp.storage import character_io as cio
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    os.makedirs(s.characters_dir, exist_ok=True)
    ch = cio.load(mk.PATH)
    ch = replace(ch, trauma=trauma, injuries=ch.injuries + (Injury(SCAR, "heavy", 1, permanent=True),))
    cio.save(ch, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.show()
    QAPP.processEvents()
    return s, w


SCAR = "\u0428\u0440\u0430\u043c"


def _injuries():
    s, w = klementin_hurt("injuries", 7)
    b = w.blocks["tabs"]
    page = b.tab_page("injuries")
    b.show_tab("injuries")
    QAPP.processEvents()
    page.severity.setCurrentIndex(0)                       # light: -2 OT
    page.buttons["take"].click()
    ot = s.character.trauma
    names = [r[1] for r in page.rows]
    light = next(i for i, r in enumerate(page.rows) if not r[4])
    page.select(light)
    QAPP.processEvents()
    heal_text, tip = page.buttons["heal"].text(), page.buttons["heal"].toolTip()
    rl = page.rows[light][3]
    pic = shot(b, "injuries_tab_dark.png")
    page.buttons["heal"].click()
    after = (len(s.character.injuries), s.character.trauma)
    scar = next(i for i, r in enumerate(page.rows) if r[4])
    page.select(scar)
    QAPP.processEvents()
    page.buttons["heal"].click()
    warned = "\u0441\u044e\u0436\u0435\u0442\u0443" in b.message.text()
    left = len(s.character.injuries)
    page.severity.setCurrentIndex(1)                       # medium: needs 5 OT, 5 left -> taken; then 0 left
    page.buttons["take"].click()
    page.buttons["take"].click()
    refused = NO_OT in b.message.text()
    return (ot, len(names), heal_text, ("(%d)" % rl) in tip, after, warned, left, s.character.trauma, refused, pic)


S.case("injuries", "GP21: OT 7, a light injury taken (-2 = 5); 'Travma vylechena' with the RL in the hover removes it, "
       "OT stays 5; a permanent one is removed with the warning; medium (-5 = 0), again: 'Ne khvataet OT'",
       (5, 2, HEALED, True, (1, 5), True, 0, 0, True, True))(_injuries)


# ------------------------------------------------------------------ P3 add an item
ROPE = "\u0412\u0435\u0440\u0451\u0432\u043a\u0430"
FLASK = "\u0424\u043b\u044f\u0433\u0430"


def _add_item():
    s, w = klementin("item")
    b = w.blocks["tabs"]
    page = b.tab_page("inventory")
    b.show_tab("inventory")
    label = page.buttons["new_item"].text()                     # package 79b: "Create..."
    n0 = len(s.character.items)
    page.quick_item("bag")
    dlg = w.item_dialog
    dlg.name.setText(ROPE)
    dlg.weight.setValue(3)
    dlg.quantity.setValue(2)
    dlg.place.setCurrentIndex(dlg.place.findData("bag"))
    dlg.slot.setCurrentIndex(dlg.slot.findData("belt"))
    dlg.accept()
    it = s.character.items[-1]
    rope = (it.name, it.weight_l, it.quantity, it.slot, it.carried, it.pouch, it.source)
    in_rows = ROPE in page.table.item([r[0] for r in page.rows].index(it.iid), 0).text()
    page.quick_item("bag")
    dlg = w.item_dialog
    dlg.name.setText(FLASK)
    dlg.weight.setValue(12)
    dlg.place.setCurrentIndex(dlg.place.findData("pouch"))
    dlg.accept()
    warned = bool(b.message.text())
    page.quick_item("bag")
    w.item_dialog.accept()                     # no name: nothing added
    return label, len(s.character.items) - n0, rope, in_rows, s.character.items[-1].pouch, warned


S.case("add-item", "GP22: 'Dobavit' predmet' -> the short form: Verevka 3 L x 2, bag, slot belt: in the inventory at "
       "once (own); Flyaga 12 L to the unload (10 L): added with a warning; no name: nothing",
       ("\u0421\u043e\u0437\u0434\u0430\u0442\u044c...", 2,
        (ROPE, 3, 2, "belt", True, False, "own"), True, True, True))(_add_item)


# ------------------------------------------------------------------ P4 skills: sources, remove
def _skills():
    s, w = klementin("skills")
    b = w.blocks["tabs"]
    page = b.tab_page("skills")
    b.show_tab("skills")
    i = [r[0] for r in page.rows].index("know_magic")
    tip = page.table.item(i, page.BONUS_COL).toolTip()
    page.select(i)
    page.buttons["sources"].click()
    v = w.sources.view
    rows = [(r["name"], r["value"]) for r in v["rows"] if r["value"]]
    title = w.sources.windowTitle()
    remove_hidden = not page.buttons["remove_taken"].isVisible()
    s.set_editor_mode(True)
    w.refresh_all() if hasattr(w, "refresh_all") else page.refresh(s)
    QAPP.processEvents()
    i = [r[0] for r in page.rows].index("know_magic")
    page.select(i)
    page.buttons["remove_taken"].click()
    gone = "know_magic" not in [k.name for k in s.character.skills]
    s.set_editor_mode(False)
    return (v["total"], rows, "+6" in tip and "+3" in tip, "\u00ab" in title, remove_hidden, gone)


S.case("skills", "GP24: know_magic of Klementin = ranks 1 + Int 2 + advanced 3 = +6: the hover and the Sources window "
       "name every part; Remove only in the editor mode removes the skill",
       (6, [("source.skill_ranks", 1), ("stat.int", 2), ("source.skill_tier", 3)], True, True, True, True))(_skills)


# ------------------------------------------------------------------ P8 pack warnings, P5 trigger notes
GROUP = "\u0413\u0440\u0443\u043f\u043f\u0430 \u0432\u044b\u0431\u043e\u0440\u0430"
SOURCE = "\u0418\u0441\u0442\u043e\u0447\u043d\u0438\u043a \u043d\u0430\u043f\u043e\u043c\u0438\u043d\u0430\u043d\u0438\u044f"


def catalogs(w):
    from wp.ui.page_window import open_page
    pw = open_page(w, "catalogs")
    pw.page.show_packs()
    QAPP.processEvents()
    return pw


def pick(p, eid):
    p.select([getattr(r, "id", None) for r in p.rows].index(eid))
    QAPP.processEvents()


def _pack_warnings():
    s, w = klementin("packwarn")
    pw = catalogs(w)
    pick(pw.page, "volsh_school_evocation")
    r = pw.page.act("add")
    text = pw.message.text()
    return (r.ok, GROUP in text, "volshebnik_school" in text, "2" in text and "1" in text, not pw.message.isHidden())


S.case("pack-warnings", "GP30: Klementin (a school taken) adds the pack of a second school: the catalog window shows "
       "'Gruppa vybora <names>: vybrano 2, a mozhno 1' with the ability names, no raw group id",
       (True, True, False, True, True))(_pack_warnings)


def _notes():
    s, w = klementin("notes")
    pw = catalogs(w)
    pick(pw.page, "volsh_prof_2")
    pw.page.act("add")                     # professionalism 2: its reminder becomes a trigger note
    QAPP.processEvents()
    rem = w.blocks["reminders"]
    rem.refresh(s)
    QAPP.processEvents()
    pack_notes = [n for n in s.character.trigger_notes if n.source == "pack:volsh_prof_2"]
    nid = pack_notes[0].nid
    row = rem.trigger_rows.get(nid, {})
    tip = row["text"].toolTip() if row else ""
    shown = bool(row) and "delete" in row
    row["delete"].click()
    QAPP.processEvents()
    gone = all(n.nid != nid for n in s.character.trigger_notes)
    s.undo() if hasattr(s, "undo") else None
    back = any(n.nid == nid for n in s.character.trigger_notes)
    return len(pack_notes), shown, SOURCE in tip and "2" in tip, gone, back


S.case("trigger-notes", "GP26: the professionalism pack reminder is a note of the reminders block with the source "
       "(the pack name) on hover and 'Ubrat'': removed; undo brings it back",
       (1, True, True, True, True))(_notes)


# ------------------------------------------------------------------ P6 attack list
MULT = "\u00d7"


def _attacks():
    s, w = klementin("attacks")
    from wp.ui.page_window import open_page
    p = open_page(w, "catalogs").page
    p.kind.setCurrentIndex(p.kind.findData("weapons"))
    QAPP.processEvents()
    p.choose_module("")       # package 93: Ranniag has a dagger of its own
    pick(p, "dagger")
    p.act("add")
    iid = s.character.items[-1].iid
    s.dispatch("equip_hands", iid=iid)
    s.dispatch("add_attack", iid=iid, group="basic_simple")
    b = combat(w)
    b.press("combat")
    s.dispatch("set_morale", value=7)        # pressure 7 -> morale bonus +3 (the pressure case above)
    QAPP.processEvents()
    al = b.attack_list
    rid = iid + ":basic_simple:one"
    dag = al.widgets[("attack", rid)]
    una = al.widgets[("attack", "unarmed")]
    hit_tip = dag["button"].toolTip()
    first = (dag["button"].text(), dag["damage"].text(), dag["crit"].text().replace(MULT, "x"), dag["type"].text(), una["button"].text(),
             una["damage"].text())
    tips = ("\u0411\u0411\u0410" not in hit_tip, "\u0421\u0438\u043b\u0430" not in hit_tip,   # package 93 3.5: no zero rows
            "\u043e\u0440\u0430\u043b\u044c  +3" in hit_tip, "morale" not in hit_tip)
    dag["button"].click()
    QAPP.processEvents()
    dag = b.attack_list.widgets[("attack", rid)]
    second = (s.character.iterative_count, dag["button"].text())
    pic = shot(b, "combat_attacks_dark.png", (620, 640))
    return first, tips, second, pic


S.case("attack-list", "GP27 / GP62: Klementin (BAB 0, Str 10) with a dagger in the hand and pressure 7 (morale +3): "
       "'Kinzhal +3', 'uron 1d4+3' with its types (package 73), 'krit 19-20 x2, podtverzhdenie +0' (package 87B), blizhnij boj; 'Bezoruzhnyj +3', 'uron 1d3+3'; the hover names "
       "BBA +0 (package 60: the owner term), Sila +0 and 'shkala morali' (no raw id); the button = use_attack: count 1, next 'Kinzhal -2'",
       (("\u041a\u0438\u043d\u0436\u0430\u043b +3", "\u0443\u0440\u043e\u043d 1d4+3 "
         "\u043a\u043e\u043b\u044e\u0449\u0435\u0435/\u0440\u0443\u0431\u044f\u0449\u0435\u0435", "\u043a\u0440\u0438\u0442 19-20 x2, "
          "\u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0438\u0435 +0",
         "\u0431\u043b\u0438\u0436\u043d\u0438\u0439 \u0431\u043e\u0439", "\u0411\u0435\u0437\u043e\u0440\u0443\u0436\u043d\u044b\u0439 +3", "\u0443\u0440\u043e\u043d 1d3+3 "
         "\u0434\u0440\u043e\u0431\u044f\u0449\u0435\u0435"),
        (True, True, True, True), (1, "\u041a\u0438\u043d\u0436\u0430\u043b \u22122"), True))(_attacks)


# ------------------------------------------------------------------ P7 training tab
MAGIC_BODY = "\u041c\u0430\u0433\u0438\u0447\u0435\u0441\u043a\u043e\u0435 \u0442\u0435\u043b\u043e"


def blank(tag):
    from wp.model import factory
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    s.new("Hero", replace(factory.new_character(), training=2000))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def _training_tab():
    s, w = blank("training")
    w.blocks["tabs"].select("training")
    QAPP.processEvents()
    page = w.blocks["tabs"].pages["training"]
    page.show_locked.setChecked(True)
    QAPP.processEvents()
    ids = [r[0] for r in page.cat_rows]
    i = ids.index("ragmal_mana")
    cells = [page.catalog.item(i, c).text() for c in range(page.catalog.columnCount())]
    tip = page.catalog.item(i, 0).toolTip()
    names = (MAGIC_BODY in cells[-1], "Ranniag" if "Ranniag" in tip else "", "magic_body" not in tip + "".join(cells))
    page.show_locked.setChecked(False)
    QAPP.processEvents()
    before = len(page.cat_rows)
    r = s.catalog_command("trainings", "catalog_add_entry", fields={"name": "Gruppa krika", "price": 50, "module": "core"})
    QAPP.processEvents()
    after = [r2[1] for r2 in page.cat_rows]
    refused = s.dispatch("buy_training", training=ui_data.catalog_entry(s, "trainings", "ragmal_mana"))
    text = i18n.text_for(refused, "ru")
    return names, r.ok, len(after) - before, "Gruppa krika" in after, refused.reason, "ragmal" not in text


S.case("training-tab", "GP69: the locked hover / state name the ability ('Magicheskoe telo'), the module column the "
       "module name (Ranniag), no id; GP12b: a new own training appears at once (no show-locked toggle); the locked "
       "Buy names the training, no id",
       ((True, "Ranniag", True), True, 1, True, "training_locked", True))(_training_tab)


if __name__ == "__main__":
    sys.exit(S.run())
