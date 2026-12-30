"""Package 78 B6 (weapon mastery, the whole way through the window): a new character, own groups "Saws" (scale 2) and
"Axes" in the own catalog, own weapon in both groups, qualification Skilled: the attack is -4 -> combat basics of Saws
(100) -> 0; "Use as" Axes -> -4; back. Also the bonus dialog and the sheet editor. See model/test_pkg78b.
Run: python Wp_claude/tests/ui/test_p78b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import factory  # noqa: E402
from wp.model import mastery as mst  # noqa: E402
from wp.ui import records_dialog as rd  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402
from wp.ui.window import MainWindow  # noqa: E402

S = Suite("test_p78b")
SKILLED = "\u041e\u043f\u044b\u0442\u043d\u044b\u0439"
SAWS, AXES, SAW = "\u041f\u0438\u043b\u044b", "\u0422\u043e\u043f\u043e\u0440\u044b", "\u041c\u0435\u0447-\u043f\u0438\u043b\u0430"
NOT_QUALIFIED = "\u041d\u0435 \u0432\u043b\u0430\u0434\u0435\u0435\u0442\u0435"


def window(tag):
    s = Session(os.path.join(kit.TMP, tag, "characters"), os.path.join(kit.TMP, tag, "settings"))
    w = MainWindow(s, quiet=True, system_dark=True)
    w.set_setting("language", "ru")
    w.set_setting("hints_off", True)
    s.new("Hero", replace(factory.new_character(), training=500))
    w.character_changed()
    w.resize(1366, 768)
    w.show()
    kit.settle()
    return s, w


VIEW_OF = {"weapons": "weapon", "weapon_groups": "group", "armor_shields": "armor", "items": "thing", "statuses": "buff"}


def new_entry(s, w, kind, texts, rows=()):
    """The player's own catalog entry: the catalog page of the kind, "new entry" (editor mode), the fields, Save."""
    s.set_editor_mode(True)
    page = open_page(w, "catalogs").page
    page.types.setCurrentIndex(1 + list(ui_data.catalog_kinds()).index(kind))
    kit.settle()
    d = page.act("new_entry").pick(VIEW_OF[kind])
    for key, value in texts.items():
        d.set_text(key, value)
    for key, values in rows:
        for v in values:
            d.widgets[key].add_row(v)
    assert d.save(), d.message.text()
    s.set_editor_mode(False)
    return page


def add(w, s, kind, name):
    page = open_page(w, "catalogs").page
    page.types.setCurrentIndex(1 + list(ui_data.catalog_kinds()).index(kind))
    page._show()
    kit.settle()
    page.select([getattr(r, "name", "") for r in page.rows].index(name))
    kit.settle()
    return page.act("add")


def group_id(s, name):
    from wp.catalog import store as cs
    return next(e["id"] for e, _l in cs.merged(s.catalog("weapon_groups")) if e["name"] == name)


def training(w):
    w.blocks["tabs"].select("training")
    kit.settle()
    return w.blocks["tabs"].pages["training"]


def row(w, iid):
    al = w.blocks["combat"].attack_list
    kit.settle()
    r = next(r for r in al.rows if r.get("weapon") == iid)
    b = al.widgets[(r["kind"], r["id"])]["button"]
    return r["to_hit"], b.text(), b.toolTip()


def use_as(w, s, iid, way):
    """"Edit" of a bought weapon outside the editor mode: the form with only "Use as"."""
    w.blocks["tabs"].select("inventory")
    kit.settle()
    page = w.blocks["tabs"].pages["inventory"]
    d = page.edit_item(next(i for i in s.character.items if i.iid == iid))
    only = tuple(d.widgets)
    d.set_text("use_way", way)
    assert d.save(), d.message.text()
    return only


@S.case("way", "-4; combat basics of Saws 100 -> 0; use as Axes -> -4; back to Saws 0; the row names the way",
        ((4, 0, 4, 0), 400, ("use_way",), True, True, True))
def _():
    s, w = window("way")
    new_entry(s, w, "weapon_groups", {"name": SAWS, "scale": "2", "difficulty": "1"})
    new_entry(s, w, "weapon_groups", {"name": AXES, "scale": "2", "difficulty": "1"})
    saws, axes = group_id(s, SAWS), group_id(s, AXES)
    new_entry(s, w, "weapons", {"name": SAW, "required_level": "4", "damage_medium": "1d8", "hands": "1"},
              [("groups", [{"group": saws}, {"group": axes}])])
    add(w, s, "weapons", SAW)
    iid = s.character.items[-1].iid
    assert s.dispatch("equip_hands", iid=iid).ok
    kit.settle()
    first, text, tip = row(w, iid)
    said = NOT_QUALIFIED in tip
    tr_page = training(w)
    tr_page.purchases.choose("buy_combat_basics", saws)
    tr_page.purchases.buy()
    second, text2, tip2 = row(w, iid)
    only = use_as(w, s, iid, axes)
    third = row(w, iid)[0]
    use_as(w, s, iid, saws)
    fourth, text4, _t = row(w, iid)
    base = second                           # qualified: what the attack is without the penalty
    return ((base - first, second - base, base - third, fourth - base), s.character.training, only,
            said and NOT_QUALIFIED not in tip2, SAWS in text and SAWS in text4, saws not in text)


@S.case("table", "the Training tab lists the groups by name with the level in words and the next price; a group added from the catalog "
        "stands there; no id is shown", (True, True, True))
def _():
    s, w = window("table")
    new_entry(s, w, "weapon_groups", {"name": SAWS, "scale": "2", "difficulty": "1"})
    saws = group_id(s, SAWS)
    add(w, s, "weapon_groups", SAWS)
    page = training(w)
    table = page.mastery.table
    texts = [[table.item(i, c).text() for c in range(3)] for i in range(table.rowCount())]
    saw = next(t for t in texts if t[0] == SAWS)
    ids = [e.weapon.name for e in s.character.weapons]
    return (saw[1] == w.tr("mastery.level.0"), saw[2] == "60", not any(x in ids for t in texts for x in t))


@S.case("bonuses", "level 7: the button says 3 free slots; three picks in the dialog raise the attack by 1; a chosen one is locked in play",
        (True, 1, True, True))
def _():
    s, w = window("bonus")
    s.set_editor_mode(True)
    dlg = rd.open_records(w)
    dlg.kind.setCurrentIndex(dlg.kind.findData("weapons"))
    dlg.select("unarmed_combat")
    edit = dlg.act("edit")
    edit.grades.setValue(7)
    edit.accept()
    s.set_editor_mode(False)
    kit.settle()
    before = row(w, "unarmed")[0]
    page = training(w)
    b = page.mastery.buttons["unarmed_combat"]
    said = "3" in b.text()
    d = page.mastery.open_bonuses("unarmed_combat")
    for slot, bonus in ((5, "attack_1"), (6, "crit_1"), (7, "parry_1")):
        box = d.combos[slot]
        box.setCurrentIndex(box.findData(bonus))
        d.choose(slot, bonus)
    kit.settle()
    after = row(w, "unarmed")[0]
    locked = not d.combos[5].isEnabled()
    free = "0" in page.mastery.buttons["unarmed_combat"].text()
    return said, after - before, locked, free


@S.case("editor-remove", "the sheet editor adds a named weapon and takes it off again", (True, True))
def _():
    s, w = window("editor")
    s.dispatch("add_own_item", name="Nirgod", slot="hands")
    iid = s.character.items[-1].iid
    s.set_editor_mode(True)
    s.dispatch("edit_entry", collection="items", oid=iid, groups=("contact",))
    dlg = rd.open_records(w)
    dlg.kind.setCurrentIndex(dlg.kind.findData("weapons"))
    wid = mst.way_id(mst.named_id(iid), "contact")           # package 102, A12: learned inside one group
    dlg.weapon.setCurrentIndex(dlg.weapon.findData(wid))
    dlg.act("add")
    added = mst.node(s.character, wid) is not None
    dlg.select(wid)
    dlg.act("remove")
    return added, mst.node(s.character, wid) is None


if __name__ == "__main__":
    sys.exit(S.run())
