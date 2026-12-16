"""Package 52 in the window (offscreen; without PySide6 the suite is SKIPPED, exit 0): the four containers, the
requirements, the qualification search and the Class tab through the real tabs, buttons and dialogs.
- Inventory: catalog Add (healing potion: consumable, 3 x 1 L), New item (the name prompt + the short form), To unload,
  To base, To bag, Use (the potion 1 -> 0), the hover (source, place), "I meet the conditions", Drop (asks first);
- Doll: the ring of the catalog into its slot fingers, a hat into the fingers (wrong slot: a warning, worn), Take off;
- Base: New base item into the tower slots (a Klementin-like wizard with professionalism 2 + the tower: 0 / 4 / 6,
  Q339), "X of Y used" on the Base and Class tabs, Take to bag;
- Training: the name search finds the qualification sample (no price);
- Class tab: Klementin: the class record with the source "Volshebnik", professionalism 1, the tower 0 of 0; Add own
  ability (an active with 2 charges and the hover number "2 * level" = 2), saved and reloaded.
Numbers by hand: potions 3 x 1 L = 3 L of the unload 10 L; a bandage 2 -> 1 after Use; base 5 slots; tower 2 x professionalism at professionalism 2 = 4.
Texts from wp/i18n/ru.json. Run: python Wp_claude/tests/ui/test_p52.py"""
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
    from PySide6.QtWidgets import QApplication
except ImportError:
    print("test_p52: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import class_kit as ck  # noqa: E402
import make_clementine as mk  # noqa: E402

from wp.app.session import Session  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import actives  # noqa: E402
from wp.model import gear_view as gv  # noqa: E402
from wp.model.character import Character, Item  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p52")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p52_")


def ru(key, **p):
    return i18n.t(key, "ru", **p)


def window(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    return s, w


def started(tag, ch=None):
    s, w = window(tag)
    s.new("Hero", ch or Character(training=2000))
    w.character_changed()
    QAPP.processEvents()
    return s, w


def page(w, tab):
    w.blocks["tabs"].select(tab)
    QAPP.processEvents()
    return w.blocks["combat"].pages[tab]


def row_of(p, iid):
    return [r[0] for r in p.rows].index(iid)


def catalog_add(w, kind, eid):
    cp = open_page(w, "catalogs").page
    cp.kind.setCurrentIndex(cp.kind.findData(kind))
    QAPP.processEvents()
    cp.select([r.id for r in cp.rows].index(eid))
    return cp.buttons["add"].click()


def _inventory():
    s, w = started("inv", Character(training=2000, items=(Item("bint", "Bint", consumable=True, quantity=2,
                                                                weight_l=1),)))
    catalog_add(w, "items", "healing_potion")
    inv = page(w, "inventory")
    inv.press("new_item")                  # package 58 (GP22): the short form "Dobavit' predmet"
    form = type(w.item_dialog).__name__ if getattr(w, "item_dialog", None) is not None else ""
    w.item_dialog.name.setText("Fonar'")
    w.item_dialog.slot.setCurrentIndex(w.item_dialog.slot.findData("belt"))     # package 69: no slot = a base item
    w.item_dialog.accept()
    own = s.character.items[-1]
    inv.refresh(s)
    inv.select(row_of(inv, "healing_potion"))
    inv.press("to_pouch")
    unload = page(w, "pouch")              # package 69: the unload is a tab of its own
    pouch = (gv.place(s.character.item("healing_potion")), unload.summary.text().count(ru("gear.pouch_counter", used=3,
                                                                                         max=10)))
    inv = page(w, "inventory")
    inv.select(row_of(inv, own.iid))
    inv.press("to_base")
    at_base = page(w, "base")
    base = (gv.place(s.character.item(own.iid)), ru("gear.base_slots", used=1, max=5) in at_base.buy_slots.text())
    tip = at_base.table.item(row_of(at_base, own.iid), 0).toolTip()
    hover = (ru("gear.hover.source", source=ru("gear.source.own")) in tip,
             ru("gear.hover.place", place=ru("gear.place.base")) in tip)
    at_base.select(row_of(at_base, own.iid))
    at_base.press("take")
    back = gv.place(s.character.item(own.iid))
    inv = page(w, "inventory")
    inv.select(row_of(inv, "bint"))
    inv.press("use")
    used = s.character.item("bint").quantity
    w.answer = True
    inv.select(row_of(inv, own.iid))
    inv.press("drop")
    return (own.source, form, pouch, base, hover, used, back, any(i.iid == own.iid for i in s.character.items))


S.case("inventory", "catalog Add, New item + form, To unload, To base, hover, Use, To bag, Drop",
       ("own", "QuickItemDialog", ("pouch", 1), ("base", True), (True, True), 1, "bag", False))(_inventory)


def _requirements():
    it = Item("staff", "Posoh", kind="weapon", hands=2, requirements="Int 13", qualification_n=1)
    s, w = started("req", Character(training=2000, items=(it,)))
    inv = page(w, "inventory")
    inv.select(0)
    inv.press("to_base")                   # the checkbox works wherever the thing lies: the base tab, then the bag
    ticks = page(w, "base")
    ticks.select(0)
    shown = ticks.meets.isVisibleTo(ticks)
    ticks.press("take")
    inv = page(w, "inventory")
    inv.select(0)
    mark0 = inv.table.item(0, inv.COLS.index("state")).text().endswith(chr(0x26a0)) and shown
    tip = inv.table.item(0, 0).toolTip()
    inv.press("hands")
    msg = w.blocks["combat"].message.text()
    held = s.character.item("staff").in_hands
    s.dispatch("unequip_hands", iid="staff")
    w.character_changed()
    inv = page(w, "inventory")
    inv.select(0)
    inv.meets.setChecked(True)
    ticked = s.character.item("staff").requirements_met
    return (mark0, ru("warning.requirements_unmet") in tip, ru("warning.qualification_missing") in tip, held,
            ru("warning.requirements_unmet") in msg, ticked)


# unticked requirements + qualification level 1 of this item not bought (package 55): the yellow mark, both warnings in the hover; taken in the hands
# anyway with the warning; the checkbox ticks it
S.case("requirements", "requirements: mark, hover warnings, never blocked, the checkbox",
       (True, True, True, True, True, True))(_requirements)


def _doll():
    hat = Item("hat", "Shlyapa", slot="head")
    s, w = started("doll", Character(training=2000, items=(hat,)))
    catalog_add(w, "items", "ring_of_guard")
    d = page(w, "doll")
    entries = [r[0] for r in d.rows]
    name = s.character.item("ring_of_guard").name
    d.click("fingers")                     # package 69: a click on an empty slot lists what fits it from the bag
    d.choices[name].trigger()
    ring = gv.place(s.character.item("ring_of_guard")), s.character.item("ring_of_guard").worn_slot or "fingers"
    d.click("neck")                        # the hat does not fit: it stands under "an item of another slot"
    d.choices["Shlyapa"].trigger()
    warn = w.blocks["combat"].message.text().endswith(ru("warning.wrong_slot"))
    hat_at = s.character.item("hat").worn_slot, s.character.item("hat").slot, s.character.item("hat").equipped
    d.click("fingers")
    d.choices[ru("gear.menu.take_off", name=name)].trigger()
    return len(entries), ring, warn, hat_at, gv.place(s.character.item("ring_of_guard"))


# 21 single slots + 2 hands = 23 rows; the ring in the fingers; the hat on the neck: warned, worn; taken off -> bag
S.case("doll", "the doll: slots, put, wrong slot warns, take off",
       (23, ("doll", "fingers"), True, ("neck", "head", True), "bag"))(_doll)


def _base_tower():
    ch = ck.at(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, professionalism=2)
    ch = ck.taken(ch, "volsh_tower")
    s, w = started("base", ch)
    b = page(w, "base")
    b.tower.setChecked(True)
    w.answer_text = "Laboratoriya"
    b.press("new_base_item")
    it = s.character.items[-1]
    b.refresh(s)
    text = b.summary.text() + b.buy_slots.text()
    c = page(w, "class")
    class_text = c.summary.text()
    b = page(w, "base")
    b.select(0)
    b.press("take")                        # package 69 (owner Q482): a base item never leaves the base, no such button
    return (it.kind, b.buttons["take"].isVisibleTo(b), it.tags, ru("gear.base_slots", used=1, max=9) in text,
            ru("gear.tower_counter", used=1, max=4) in text, ru("gear.tower_counter", used=1, max=4) in class_text,
            gv.place(s.character.item(it.iid)))


# base 5 + tower 4 = 9 slots; the new tower item takes 1: "1 of 9", the tower "1 of 4" on Base and Class; taken away
S.case("base-tower", "a base item by hand into the tower slots; X of Y on Base and Class; it stays there",
       ("base", False, ("tower",), True, True, True, "base"))(_base_tower)


def _training_search():
    s, w = started("train")
    t = page(w, "training")
    t.search.setText(QUALI)
    QAPP.processEvents()
    return [r[0] for r in t.cat_rows], QUALI_PRICE in t.catalog.item(0, 2).text()


# package 55: the sample entry is gone; the search "Kvali" finds the catalog training of the purchase "Kvalifikaciya s
# predmetom" (RULES/training.md: 50 x N); its price is the rule text (the item and the level are chosen in its window)
QUALI = "\u041a\u0432\u0430\u043b\u0438"
QUALI_PRICE = "50 \u00d7 N"
S.case("training-search", "the Training tab search finds the item qualification training; the price is the rule 50 x N",
       (["tr_item_qualification"], True))(_training_search)


def _class_tab():
    s, w = window("cls")
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    QAPP.processEvents()
    c = page(w, "class")
    name = s.character.class_info.name
    text = c.summary.text()
    lines = (ru("class_tab.number", label=ru("class_tab.n.mana"), value=2,   # package 54: the class table source
                source=ru("class_tab.src.table", name=name)) in text,
             ru("class_tab.number", label=ru("class_tab.n.will"), value=2, source=name) in text,
             ru("class_tab.professionalism", n=1) in text, ru("gear.tower_counter", used=0, max=0) in text,
             ru("tab.placeholder", name=ru("tab.class")) in text)
    dlg = c.press("add_own")
    dlg.title.setText("Udar")
    dlg.mode.setCurrentIndex(dlg.mode.findData("active"))
    dlg.charges.setValue(2)
    dlg.recharge.setCurrentIndex(dlg.recharge.findData("short_rest"))
    dlg.number_name.setText("Uron")
    dlg.number_formula.setText("2 * level")
    dlg.accept()
    QAPP.processEvents()
    row = next(r for r in actives.rows(s.character) if r[2] == "Udar")
    w.actions["save"].trigger()
    w.files.open_name("clementine")
    QAPP.processEvents()
    again = next(r for r in actives.rows(s.character) if r[2] == "Udar")
    return lines, row[4]["numbers"], row[4]["charges"], again[4]["charges"], len(page(w, "class").rows)


# Klementin (owner sheet, package 51): class mana 2, Will 2 from "Volshebnik", professionalism 1, no tower (0 of 0), no
# placeholder; the own active: "2 * level" at level 1 = 2, 2 charges; after save and reload still there
S.case("class-tab", "the Class tab: the record with sources, professionalism, tower; Add own ability saved",
       ((True, True, True, True, False), (("Uron", 2),), (2, 2), (2, 2), 1))(_class_tab)

SHOTS = os.path.join(HERE, "..", "ui_shots")


def _shots():
    """Dark theme screenshots of the changed tabs (owner package 39: only the changed UI, dark only)."""
    ch = ck.at(ck.pack(ck.hero(stats={"int": 16}), "volshebnik_1").state, professionalism=2)
    ch = ck.taken(ch, "volsh_tower")
    items = (Item("sword", "Mech", kind="weapon", hands=1, weight_l=20, in_hands=True, hand="right"),
             Item("ring", "Kolco", slot="fingers", equipped=True, requirements="Int 13"),
             Item("potion", "Zelye", consumable=True, quantity=3, weight_l=1, pouch=True),
             Item("lab", "Laboratoriya (1)", kind="base", base_buff=True, carried=False, tags=("tower",)))
    s, w = started("shots", Character(**dict(ch.__dict__, items=items)))
    w.resize(1280, 800)
    w.show()
    w.choose_theme("dark")
    out = []
    os.makedirs(SHOTS, exist_ok=True)
    for tab in ("class",):                 # package 69: the item tabs are in test_p69
        page(w, tab)
        path = os.path.join(SHOTS, "tab_%s_dark.png" % tab)
        out.append(bool(w.blocks["combat"].grab().save(path, "PNG")) and os.path.getsize(path) > 0)
    w.close()
    return out


S.case("shots", "the dark screenshot of Class", [True])(_shots)

if __name__ == "__main__":
    sys.exit(S.run())
