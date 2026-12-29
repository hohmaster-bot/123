"""Package 79 D: Settings > quick access (the radial menus): add, rename, delete, order, the key, the source, the items of a
list with the chooser, the picture; the tray menu and the key table open the same section.
Run: python Wp_claude/tests/ui/test_p79e.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from _p75_kit import lite, settle  # noqa: E402

from wp.app import key_table as kt  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p79e")


def box(tag):
    s, w, m = lite(tag, enter=False)
    page = open_page(w, "settings").page
    page.open_section("quick")
    settle()
    return s, w, m, page.radial


def names(listw):
    return [listw.item(i).text() for i in range(listw.count())]


@S.case("shown", "the ten shipped menus with their keys; the hint of one line; the picture of the circle", (True, 10, True, True))
def _():
    s, w, m, b = box("shown")
    rows = names(b.menus)
    ok = rows[0].endswith("F1") and rows[1].endswith("F2") and rows[2].endswith("F3")
    return ok, b.menus.count(), b.note.text() == w.tr("menus.hint"), not b.preview.pixmap().isNull()


@S.case("add-rename-delete", "add with a name, rename, delete with a question (no = stays)", ("Spells", "Magic", 11, 10, ""))
def _():
    s, w, m, b = box("add")
    w.answer_text = "Spells"
    b.buttons["add"].click()
    settle()
    added = rm.menu_name(w.tr, b.chosen())
    w.answer_text = "Magic"
    b.buttons["rename"].click()
    settle()
    renamed = rm.menu_name(w.tr, b.chosen())
    w.answer = False
    b.buttons["delete"].click()
    settle()
    kept = b.menus.count()
    w.answer = True
    b.buttons["delete"].click()
    settle()
    return added, renamed, kept, b.menus.count(), b.chooser or ""


@S.case("order", "the Actions menu goes up: it is second now", ["pages", "actions", "attacks", "maneuvers", "spells", "stances", "skills",
                                                                      "creature_1", "creature_2", "creature_3"])
def _():
    s, w, m, b = box("order")
    b.menus.setCurrentRow(2)
    b.buttons["up"].click()
    settle()
    return [x["id"] for x in rm.menus(s)]


@S.case("items", "an own list: add by the chooser of the quick panel, move, remove; other sources have no item buttons",
        (["rest", "heal"], ["heal"], False, True))
def _():
    s, w, m, b = box("items")
    w.answer_text = "Mine"
    b.buttons["add"].click()
    settle()
    for cid in ("heal", "rest"):
        d = b.item_add()
        d.show_kind(qc.COMMAND)
        d.choose(cid)
        d.take()
        settle()
    b.items.setCurrentRow(1)
    b.buttons["item_up"].click()
    settle()
    moved = [x["id"] for x in b.chosen()["items"]]
    b.items.setCurrentRow(0)
    b.buttons["item_remove"].click()
    settle()
    left = [x["id"] for x in b.chosen()["items"]]
    b.menus.setCurrentRow(1)           # Attacks
    settle()
    attack = b.buttons["item_add"].isVisibleTo(b)
    return moved, left, attack, b.items.count() > 0


@S.case("source", "the source of a menu is chosen in the list", ("maneuvers", True))
def _():
    s, w, m, b = box("source")
    b.menus.setCurrentRow(2)
    i = b.source.findData("maneuvers")
    b.source.setCurrentIndex(i)
    b.source.activated.emit(i)
    settle()
    return rm.menu(s, "actions")["source"], b.source_note.text() == w.tr("menus.items_auto.maneuvers")


@S.case("key", "the key row of the chosen menu sets the key of its action", ("F9", True))
def _():
    s, w, m, b = box("key")
    b.menus.setCurrentRow(2)
    settle()
    row = b.key_rows["menu:actions"]
    row.choose("F9")
    settle()
    return kt.key_of(s, "menu:actions"), b.menus.item(2).text().endswith("F9")


@S.case("same-window", "the tray line and the button of the key table open this section", (2, 2))
def _():
    s, w, m = lite("same")
    m.act("menus")
    page = w.page_windows["settings"].page
    first = page.sections.currentRow()
    page.open_section("keys")
    page.keys.menus.click()
    settle()
    return first, page.sections.currentRow()


if __name__ == "__main__":
    sys.exit(S.run())
