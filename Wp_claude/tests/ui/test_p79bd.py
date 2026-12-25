"""Package 79b part D: the small pictures beside names - the kind of a weapon (its own, else its group's), the coloured
square of armor and shields with the word on hover, a base buff that is used (lightning, "1/2"), the chooser of the
forms; an active base buff used from the base, a quick cell and a radial menu; the credits of the icons.
Run: python Wp_claude/tests/ui/test_p79bd.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import about  # noqa: E402
from wp.app import icons as ic  # noqa: E402
from wp.model.character import Item, Usage  # noqa: E402
from wp.ui import icons as ui_icons  # noqa: E402
from wp.ui import radial_window  # noqa: E402

from test_p79ba import hero, item, make, page  # noqa: E402
from test_p79bc import catalog, row  # noqa: E402

S = Suite("test_p79bd")
ALTAR = Item("altar", "Altar", carried=False, base_buff=True, usage=Usage(charges_max=2, charges_current=2))


def gear(s):
    return s.view("items")["gear"]


def code(s, name):
    return ic.thing(s, item(s, name), gear(s))


def cell_row(w, name):
    p = page(w, "inventory")
    return p, next(i for i in range(p.table.rowCount()) if p.table.item(i, 0).text().startswith(name))


@S.case("weapon-kind", "a weapon shows its own picture, else the one of its group, else the common weapon; kept on the item",
        ("w:axe", "w:weapon", "w:weapon", "w:dagger", "axe", "w:club"))  # package 84: never the fist from a group
def _():
    s, w = hero("d-kind")
    make(w, "weapon", {"name": "Chopper", "damage_medium": "1d8", "hands": "1", "icon": "axe"}, rows=(("groups",
         {"group": "contact"}), ))
    make(w, "weapon", {"name": "Knuckle", "damage_medium": "1d3", "hands": "1"}, rows=(("groups", {"group": "contact"}), ))
    s.dispatch("add_entry", collection="items", record=Item("odd", "Odd", kind="weapon", carried=True))
    s.dispatch("add_entry", collection="items", record=Item("stick", "Stick", kind="weapon", carried=True,
                                                            groups=("basic_simple",)))       # its group has a club
    dagger = next(e for e in _shipped() if e["id"] == "dagger")
    return code(s, "Chopper"), code(s, "Knuckle"), code(s, "Odd"), ic.entry(s, "weapons", dagger), item(s, "Chopper").icon, code(s, "Stick")


def _shipped():
    from wp.catalog import store as cs
    return cs.load_shipped("weapons").entries


@S.case("squares", "armor green / yellow / red, shields green / yellow / red; the word is in the hover; package 87B: at the end of "
        "the line, beside the name the ordinary picture", (
        ("light", "medium", "heavy", "light", "medium", "heavy"), True, ("s:armor", "m:armor:heavy", True)))
def _():
    s, w = hero("d-squares")
    colours = tuple(ic.colour_of(ic.square(side, cat)) for side, cat in (
        (ic.ARMOR, "light"), (ic.ARMOR, "medium"), (ic.ARMOR, "heavy"),
        (ic.SHIELDS, "light"), (ic.SHIELDS, "heavy"), (ic.SHIELDS, "tower")))
    s.dispatch("add_entry", collection="items", record=Item("plate", "Plate", armor=9, armor_type="heavy"))
    p, r = cell_row(w, "Plate")
    word, last = w.tr("weight.armor.heavy"), p.table.item(r, p.table.columnCount() - 1)
    return (colours, word in p.table.item(r, 0).toolTip() and word in last.toolTip(),
            (code(s, "Plate"), ic.weight(item(s, "Plate")), not last.icon().isNull()))


@S.case("size", "16 px beside a text of 13 px (100 %), at 150 % the text is 20 px and the picture 25; a row is not higher for it", (16, 25, True, False))
def _():
    s, w = hero("d-size")
    s.dispatch("add_entry", collection="items", record=Item("plate", "Plate", armor=9, armor_type="heavy"))
    p, r = cell_row(w, "Plate")
    small = p.table.iconSize().width()
    high = p.table.rowHeight(r)
    w.set_setting("ui_scale", 1.5)
    kit.settle()
    return small, ui_icons.tokens(w)[1], high <= 32, p.table.item(r, 0).icon().isNull()


@S.case("base-buff", "a base buff: a house with a spark; one that is used: lightning and its uses in the base list",
        ("s:base_buff", "s:base_buff_use", "2/2", "1/2"))
def _():
    s, w = hero("d-base")
    s.dispatch("add_entry", collection="items", record=Item("idol", "Idol", carried=False, base_buff=True))
    s.dispatch("add_entry", collection="items", record=ALTAR)
    plain, used = code(s, "Idol"), code(s, "Altar")

    def said():
        p = page(w, "base")
        return next(p.table.item(i, 0).text() for i in range(p.table.rowCount()) if p.table.item(i, 0).text().startswith(
            "Altar")).split()[-1]
    before = said()
    p = page(w, "base")
    p.select([r[0] for r in p.rows].index("altar"))
    p.buttons["use"].click()
    kit.settle()
    return plain, used, before, said()


@S.case("base-buff-cells", "an active base buff is used from a quick cell and from a radial menu", (2, 1, 0, "s:base_buff_use"))
def _():
    s, w = hero("d-cells")
    s.dispatch("add_entry", collection="items", record=ALTAR)
    w.character_changed()
    kit.settle()
    panel = w.blocks["quick_access"].panel
    kit.put(panel, 0, "item", "altar")
    start = item(s, "Altar").usage.charges_current
    kit.click(panel, 0)
    after_cell = item(s, "Altar").usage.charges_current
    mark = panel.cells[0].state.mark
    mid = w.session_settings("menu_add", name="Base").info["id"]
    w.session_settings("menu_items", mid=mid, items=({"kind": "item", "id": "altar", "name": "Altar"},))
    menu = radial_window.open_menu(w, mid)
    menu.choose(0)
    kit.settle()
    return start, after_cell, item(s, "Altar").usage.charges_current, mark


@S.case("attack-row", "the attack button and its quick cell carry the picture of the weapon", (False, "w:axe"))
def _():
    s, w = hero("d-attack")
    make(w, "weapon", {"name": "Chopper", "damage_medium": "1d8", "hands": "1", "icon": "axe"})
    it = item(s, "Chopper")
    assert s.dispatch("equip_hands", iid=it.iid).ok
    w.character_changed()
    kit.settle()
    attacks = w.blocks["combat"].attack_list
    got = next(r for r in attacks.rows if r.get("weapon") == it.iid)
    return attacks.widgets[(got["kind"], got["id"])]["button"].icon().isNull(), ic.attack(s, got)


@S.case("catalog", "names of the catalog have the pictures; a shield says its class on hover (87B: at the column of the "
        "category)", (False, True))
def _():
    s, w = hero("d-catalog")
    p = catalog(w, "armor_shields")
    cell = p.table.item(row(p, "buckler"), 0)
    kind = p.table.item(row(p, "buckler"), p.cols.index("category"))
    return cell.icon().isNull() or kind.icon().isNull(), w.tr("weight.shield.light") in kind.toolTip()


@S.case("chooser", "the form of a weapon and of a group chooses the picture by its look", (True, True, 29))
def _():
    s, w = hero("d-form")
    from wp.ui.create_dialog import open_view
    out = []
    for view in ("weapon", "group"):
        box = open_view(w, view).widgets["icon"]
        out.append(not box.itemIcon(box.findData("axe")).isNull())
    return out[0], out[1], box.count()


@S.case("credits", "every author of an icon is named in THIRD_PARTY; the licence text is a tab of the window", (True, True))
def _():
    texts = dict(about.facts()["texts"])
    authors = {r["author"] for r in ic.DATA["icons"].values()}
    return all(a in texts["third_party"] for a in authors), "Attribution 3.0" in texts["cc_by"]


if __name__ == "__main__":
    sys.exit(S.run())
