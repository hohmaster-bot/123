"""Package 73 B, C through the WINDOW: a player makes a consumable "heals 1d8 (typed) and +3 OT" without the editor mode,
a status that changes values once and starts another one when it ends (RULES/buffs.md "One-time changes"), the parts of
the weapon damage (RULES/weapons.md "Damage parts"). Expected values by hand from the package text.
Run: python Wp_claude/tests/ui/test_p73b.py"""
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
    print("test_p73b: SKIPPED (PySide6 is not installed: pip install PySide6); TOTAL 0")
    sys.exit(0)

import make_clementine as mk  # noqa: E402

from wp.app import journal_text  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p73b")
QAPP = QApplication.instance() or QApplication([])
TMP = tempfile.mkdtemp(prefix="wp_p73b_")
SHOTS = os.path.join(HERE, "..", "ui_shots")


def settle(n=4):
    for _ in range(n):
        QAPP.processEvents()


def hero(tag, theme="dark"):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    os.makedirs(s.characters_dir, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(s.characters_dir, "clementine.json"))
    w.files.open_name("clementine")
    w.choose_theme(theme)
    w.resize(1440, 900)
    w.show()
    s.dispatch("edit_sheet", hp_current=2, hp_bonus=50, trauma=1)
    settle()
    return s, w


def page(w, tab):
    w.blocks["tabs"].select(tab)
    settle()
    return w.blocks["tabs"].pages[tab]


def pick(p, iid):
    p.select([r[0] for r in p.rows].index(iid))


def rows(table, *cells):
    for row in cells:
        r = table.add_row()
        for k, v in row.items():
            table.set_cell(r, k, v)


def potion(s, w):
    """The consumable made by hand: the short form, then the button "Change" of its row; the editor mode is off."""
    p = page(w, "inventory")
    p.press("new_item")
    d = w.item_dialog
    d.name.setText("Zelje")
    d.consumable.setChecked(True)
    d.quantity.setValue(3)
    d.accept()
    iid = s.character.items[-1].iid
    p = page(w, "pouch")
    pick(p, iid)
    p.press("own_edit")
    d = w.form_dialog
    rows(d.widgets["on_use"], {"resource": "hp", "dice": "1d8"}, {"resource": "ot", "amount": "3"})
    return iid, p, d


def _potion():
    s, w = hero("potion")
    off = s.editor_mode
    iid, p, d = potion(s, w)
    saved = d.save()
    settle()
    start = s.character
    w.answer_typed = 6
    w.messages.clear()
    pick(p, iid)
    p.press("use")
    settle()
    c = s.character
    asked = [m for m in w.messages if "1d8" in m and "Zelje" in m and w.tr("resource.hp") in m]
    got = c.hp_current - start.hp_current, c.trauma - start.trauma, c.item(iid).quantity
    lines = [journal_text.text(e, "ru", c) for e in c.log[len(start.log):]]
    told = [w.tr("resource.ot") + " +3" in lines[0], w.tr("resource.hp") + " +6" in lines[-1]]
    s.undo()
    back = s.character.hp_current == start.hp_current, s.character.trauma == start.trauma, s.character.item(iid).quantity
    w.close()
    return off, saved, len(asked), got, told, back


S.case("potion", "made from the window without the editor mode; used: the question about 1d8, 6 typed: HP +6, OT +3, 2 left; "
       "both lines of the journal say what changed; one undo takes all of it back",
       (False, True, 1, (6, 3, 2), [True, True], (True, True, 3)))(_potion)


def _closed():
    """The question closed without a number: OT at once, the healing waits in the reminders with its button."""
    s, w = hero("closed")
    iid, p, d = potion(s, w)
    d.save()
    settle()
    hp = s.character.hp_current
    pick(p, iid)
    p.press("use")
    settle()
    r = w.blocks["reminders"]
    nid = s.character.trigger_notes[-1].nid
    row = r.trigger_rows[nid]
    texts = w.tr("resource.hp") in row["text"].text(), w.tr("resource.hp") in row["action"].text()
    first = s.character.hp_current - hp, s.character.trauma
    row["action"].click()                  # closed again: nothing
    still = nid in r.trigger_rows
    w.answer_typed = 5
    r.trigger_rows[nid]["action"].click()
    settle()
    out = s.character.hp_current - hp, nid in r.trigger_rows
    w.close()
    return first, texts, still, out


S.case("closed", "no number: OT 1 + 3 = 4, HP wait; the reminder names HP; its button asks again; 5 typed: HP +5, the reminder goes",
       ((0, 4), (True, True), True, (5, False)))(_closed)


def _status():
    """The short form of a status (in play): once -2 HP and +3 OT, after it another status."""
    s, w = hero("status")
    s.dispatch("edit_sheet", hp_current=9)
    for n in ("First", "Second"):
        s.dispatch("apply_status", entry={"name": n, "kind": "debuff", "duration": "infinite"}, source="own:" + n)
    a, b = (x.sid for x in s.character.statuses[-2:])
    for sid in (a, b):
        s.dispatch("remove_status", sid=sid)
    d = open_form(w, "statuses_own", a)
    rows(d.widgets["one_shot"], {"resource": "hp", "amount": "-2"}, {"resource": "ot", "amount": "3"})
    d.set_text("aftermath", b)
    saved = d.save()
    s.dispatch("activate_status", sid=a)
    c = s.character
    got = c.hp_current, c.trauma
    s.dispatch("remove_status", sid=a)
    settle()
    on = {x.name: x.active for x in s.character.statuses if x.sid in (a, b)}
    w.close()
    return saved, got, on


S.case("status", "HP 9 - 2 = 7, OT 1 + 3 = 4 at the start; First ended: Second is on by itself",
       (True, (7, 4), {"First": False, "Second": True}))(_status)


def _names():
    """The lists of the forms speak the language of the player: no raw ids of the counters and of the actions."""
    s, w = hero("names")
    iid, _p, d = potion(s, w)
    box = d.widgets["on_use"].table.cellWidget(0, 0)
    raw = [box.itemText(i) for i in range(box.count()) if box.itemText(i) == box.itemData(i)]
    s.set_editor_mode(True)
    f = open_form(w, "items", iid)
    t = f.widgets["triggers"]
    t.add_row()
    keys = [c.key for c in t.field.columns]
    bad = []
    for k in ("event", "action", "target"):
        b = t.table.cellWidget(0, keys.index(k))
        bad += [b.itemData(i) for i in range(b.count()) if b.itemData(i) and b.itemText(i) == b.itemData(i)]
    t.set_cell(0, "text", "x")
    t.set_cell(0, "action", "change_resource")
    t.set_cell(0, "target", "ot")
    t.set_cell(0, "amount", "2")
    f.save()
    trig = s.character.item(iid).triggers[0]
    w.close()
    return raw, bad, (trig.action, trig.target, trig.amount)


S.case("names", "every choice of the one-time rows and of the triggers has a name; a trigger +2 OT saved from the form",
       ([], [], ("change_resource", "ot", 2)))(_names)


def sword(s, w):
    """A sword with 1d6 of its own on the sheet, in the hands: 1d6 slashing (the card) and its form opened in play."""
    s.dispatch("add_entry", collection="items", record=Item("blade", "Mech", kind="weapon", hands=1, groups=("one_handed",), damage_small="1d4",
                                     damage_medium="1d6", dmg_type="S"))
    s.dispatch("equip_hands", iid="blade")
    s.dispatch("add_attack", iid="blade", group="one_handed", rid="r_blade")
    settle()


def damage(w):
    return w.blocks["combat"].attack_list.widgets[("attack", "r_blade")]["damage"]


def _blade():
    """The part by the form of the item, a second one by a status made in "+ Status"."""
    s, w = hero("blade")
    sword(s, w)
    before = damage(w).text()
    d = open_form(w, "items_own", "blade")
    rows(d.widgets["damage_parts"], {"dice_count": "1", "die_size": "6", "damage_type": "fire"})
    saved = d.save()
    settle()
    lab = damage(w)
    one = lab.text(), w.tr("damage_type.fire") + DASH + "Mech" in lab.toolTip()
    from wp.ui.status_add import StatusAddDialog
    sd = StatusAddDialog(w, "new")
    sd.name.setText("Moroz")
    sd.effect.target.setCurrentIndex(sd.effect.target.findData("damage_part:cold"))
    sd.effect.value.setText("1d4+1")
    sd.effect.plus.click()
    sd.take()
    settle()
    lab = damage(w)
    two = lab.text(), w.tr("damage_type.cold") + DASH + "Moroz" in lab.toolTip()
    w.close()
    return before, saved, one, two


DASH = u" \u2014 "
DMG = u"\u0443\u0440\u043e\u043d 1d6 \u0440\u0443\u0431\u044f\u0449\u0435\u0435"
FIRE, COLD = u" + 1d6 \u043e\u0433\u043e\u043d\u044c", u" + 1d4+1 \u0445\u043e\u043b\u043e\u0434"
S.case("blade", "the form of the weapon in play: + 1d6 fire; a status made in the window: + 1d4+1 cold; the hover names both sources",
       (DMG, True, (DMG + FIRE, True), (DMG + FIRE + COLD, True)))(_blade)


def _shot():
    s, w = hero("shot")
    _iid, _p, d = potion(s, w)
    rows(d.widgets["damage_parts"], {"dice_count": "1", "die_size": "6", "damage_type": "fire"})
    d.resize(760, 800)
    d.show()
    settle()
    from PySide6.QtWidgets import QScrollArea
    d.findChild(QScrollArea).ensureWidgetVisible(d.widgets["on_use"])
    settle()
    d.grab().save(os.path.join(SHOTS, "one_time_form_dark.png"), "PNG")
    w.close()
    return True


S.case("shot", "the picture of the form", True)(_shot)

def _attack_shots():
    """attack_parts_<dark|light>.png: the combat block with the sword, its own fire and the cold of a status."""
    out = []
    for theme in ("dark", "light"):
        s, w = hero("parts_" + theme, theme)
        sword(s, w)
        d = open_form(w, "items_own", "blade")
        rows(d.widgets["damage_parts"], {"dice_count": "1", "die_size": "6", "damage_type": "fire"})
        d.save()
        s.dispatch("apply_status", entry={"name": w.tr("damage_type.cold"), "kind": "buff", "duration": "infinite", "effects": [
            {"target": "damage_part:cold", "value": 1, "dice": "1d4"}]}, source="own:cold")
        settle()
        lab = damage(w)
        out.append(lab.width() >= lab.sizeHint().width() or lab.wordWrap())
        b = w.blocks["combat"]
        b.resize(620, 640)
        settle()
        b.grab().save(os.path.join(SHOTS, "attack_parts_%s.png" % theme), "PNG")
        w.close()
    return out


S.case("attack-shots", "the whole line of the damage is seen in both themes", [True, True])(_attack_shots)

if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(code)
