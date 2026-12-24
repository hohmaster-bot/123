"""Package 84 part 0.1: ONE picture of a thing (the doll, the attacks, the cells ask the same function) and the picture of
a spell set at the spell.
Run: python Wp_claude/tests/ui/test_p84a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from PySide6.QtGui import QImage, QPixmap  # noqa: E402

from wp.app import icons as ic  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.model.character import Item, Spell  # noqa: E402
from wp.ui import spell_picture  # noqa: E402

from test_p79ba import hero, item, page  # noqa: E402

S = Suite("test_p84a")


def put(s, iid, name, **kw):
    r = s.dispatch("add_entry", collection="items", record=Item(iid, name, carried=True, **kw))
    assert r.ok, r.message
    return item(s, name)


def code(s, name):
    return ic.thing(s, item(s, name), s.view("items")["gear"])


def picture_file(tag):
    path = os.path.join(kit.TMP, tag + ".png")
    img = QImage(8, 8, QImage.Format_ARGB32)
    img.fill(0xff3366cc)
    img.save(path)
    return path


@S.case("things", "a stiletto of the fist group takes its card's picture, a shield a shield, an armor its slot, "
        "unarmed combat the fist, an own weapon of the fist group the common weapon",
        ("w:dagger", "w:shield", "s:armor", "w:fist", "w:weapon", "w:staff"))
def _():
    s, w = hero("i-things")
    put(s, "st", "Stiletto", kind="weapon", groups=("contact",), source="catalog:stiletto")
    put(s, "sh", "Shield", kind="shield", shield_type="light")
    put(s, "ar", "Coat", armor_type="light", slot="armor")
    put(s, "kn", "Knuckle", kind="weapon", groups=("contact",))
    put(s, "qs", "Stick", kind="weapon", groups=("basic_simple",), source="catalog:quarterstaff")
    unarmed = next(i for i in s.character.items if i.iid == "unarmed")
    return (code(s, "Stiletto"), code(s, "Shield"), code(s, "Coat"), ic.thing(s, unarmed, s.view("items")["gear"]),
            code(s, "Knuckle"), code(s, "Stick"))


@S.case("lists", "a list of things keeps the square of the class for a shield and armor; a weapon is the same there",
        ("m:shield:light", "m:armor:light", True))
def _():
    s, w = hero("i-lists")
    put(s, "sh", "Shield", kind="shield", shield_type="light")
    put(s, "ar", "Coat", armor_type="light", slot="armor")
    put(s, "st", "Stiletto", kind="weapon", groups=("contact",), source="catalog:stiletto")
    gear = s.view("items")["gear"]
    return (ic.item(s, item(s, "Shield"), gear), ic.item(s, item(s, "Coat"), gear),
            ic.item(s, item(s, "Stiletto"), gear) == code(s, "Stiletto"))


@S.case("own", "the player's own picture wins everywhere: the doll, the list, the attack, the cell; natural claws",
        (True, True, True, True, "w:claws"))
def _():
    s, w = hero("i-own")
    put(s, "st", "Stiletto", kind="weapon", groups=("contact",), source="catalog:stiletto")
    path = picture_file("own")
    r = w.session_settings("image_add", source=path, name="x", kind="icon", user_folder=s.user_dir)
    w.session_settings("image_set_for", target_kind="item", target_id="st", image_id=r.info["id"])
    got = code(s, "Stiletto")
    gear = s.view("items")["gear"]
    row = {"weapon": "st"}
    cell = qc.state(s, w.tr, "ru", {"kind": qc.ITEM, "id": "st", "name": "Stiletto"})
    return (got.startswith(ic.OWN_MARK), ic.item(s, item(s, "Stiletto"), gear) == got, ic.attack(s, row) == got,
            cell.mark == got and bool(cell.picture), ic.attack(s, {"weapon": "beast:claws"}))


@S.case("spell", "a picture set at the spell is in the list, the cell; an old cell record still shows; a new choice "
        "goes to the spell; taken away = none", (True, True, True, True, True))
def _():
    s, w = hero("i-spell")
    s.dispatch("add_entry", collection="spells", record=Spell("sp", "Spark", 1))
    path = picture_file("spell")
    cell = {"kind": qc.SPELL, "id": "sp", "name": "Spark"}
    r = w.session_settings("image_add", source=path, name="old", kind="icon", user_folder=s.user_dir)
    w.session_settings("image_set_for", target_kind=qc.CELL, target_id="spell:sp", image_id=r.info["id"])
    old = bool(qc.state(s, w.tr, "ru", cell).picture)
    spell_picture.drop(w, "sp")
    gone = qc.state(s, w.tr, "ru", cell).picture is None
    spell_picture.store(w, "sp", "Spark", path)
    first = qc.state(s, w.tr, "ru", cell).picture
    p = page(w, "spells")
    kit.settle()
    listed = any(p.table.item(i, 0).text().strip() == "Spark" and not p.table.item(i, 0).icon().isNull()
                 for i in range(p.table.rowCount()))
    p.select(next(i for i in range(p.table.rowCount()) if p.table.item(i, 0).text().strip() == "Spark"))
    menu = p.row_menu()
    return old, gone, bool(first), listed, sorted(menu) == ["no_picture", "picture"]


if __name__ == "__main__":
    sys.exit(S.run())
