"""Package 79b part C: the list of the catalog - columns by kind, order, the folding groups of the weapons, sorting, the
price that cannot be paid, the rare buttons under "More"; the training prices are said when there is not enough.
Run: python Wp_claude/tests/ui/test_p79bc.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import purchases as pu  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

from test_p79ba import hero, make  # noqa: E402
from wp.app import module_view
module_view.put("classic", module_view.ALL)    # package 86 F4: this suite counts every module

S = Suite("test_p79bc")


def catalog(w, kind=""):
    p = open_page(w, "catalogs").page
    p.kind.setCurrentIndex(max(0, p.kind.findData(kind)) if kind else 0)
    kit.settle()
    return p


def ids(p):
    return [r.id for r in p.rows if r is not None]


def row(p, eid):
    return next(i for i, r in enumerate(p.rows) if r is not None and r.id == eid)


def text(p, eid, col):
    return p.table.item(row(p, eid), p.cols.index(col)).text()


@S.case("columns", "columns by kind, no id and no layer; a source column only when the sources differ (package 85: the "
        "things of Ranniag stand beside the basic ones)",
        (("name", "damage", "crit", "hands", "level", "does", "weight", "price", "source"),
         ("name", "category", "ac", "max_dex", "skill", "penalty", "does", "weight", "price", "source"), False, False, True))
def _():
    s, w = hero("c-columns")
    p = catalog(w, "weapons")
    weapons = p.cols
    p = catalog(w, "armor_shields")
    armor = p.cols
    every = catalog(w, "")
    return weapons, armor, "id" in every.cols, "layer" in every.cols, "source" in every.cols


@S.case("empty-column", "a column that no row of the list fills is not shown (a buckler alone has no max Dex)", (True, False))
def _():
    s, w = hero("c-empty")
    p = catalog(w, "armor_shields")
    p.source.setCurrentIndex(p.source.findData("core"))       # package 85: the basic buckler, not a shop's
    p.search.setText(p.rows[row(p, "buckler")].name)
    kit.settle()
    return "name" in p.cols, "max_dex" in p.cols


@S.case("armor-order","armor first, from light to heavy, then shields light, heavy, tower", True)
def _():
    s, w = hero("c-order")
    p = catalog(w, "armor_shields")
    seen = [(r.entry["kind"], r.entry["category"]) for r in p.rows]
    order = {"armor": 0, "shield": 1, "light": 0, "medium": 1, "heavy": 2, "tower": 3}
    return [(order[a], order[b]) for a, b in seen] == sorted((order[a], order[b]) for a, b in seen)


@S.case("groups", "weapons under headers of their groups; a click folds, a search opens, the state stays", (True, True,
        True, True, True))
def _():
    s, w = hero("c-groups")
    make(w, "weapon", {"name": "Two ways", "damage_medium": "1d8", "hands": "1"}, take=False,
         rows=(("groups", {"group": "contact"}), ("groups", {"group": "basic_simple"})))
    p = catalog(w, "weapons")
    heads = [p.table.item(i, 0).text() for i, r in enumerate(p.rows) if r is None]
    own = next(r.id for r in p.rows if r is not None and r.name == "Two ways")
    twice = ids(p).count(own) == 2                       # the preset group and the added one
    first = next(i for i, r in enumerate(p.rows) if r is None)
    before = len(ids(p))
    p.table.cellClicked.emit(first, 0)
    folded = len(ids(p)) < before and p.table.item(first, 0).text().startswith("\u25b8")
    p.search.setText("Two ways")
    kit.settle()
    opened = own in ids(p)
    p.search.setText("")
    kit.settle()
    return len(heads) >= 2, twice, folded, opened, len(ids(p)) < before


@S.case("sort", "a click on a header sorts, again the other way; the choice is kept for the kind", (True, True, True))
def _():
    s, w = hero("c-sort")
    p = catalog(w, "armor_shields")
    at = p.cols.index("weight")

    def weights():
        return [float(p.table.item(i, at).text() or 0) for i in range(p.table.rowCount())]
    p.table.horizontalHeader().sectionClicked.emit(at)
    up = weights() == sorted(weights())
    p.table.horizontalHeader().sectionClicked.emit(at)
    down = weights() == sorted(weights(), reverse=True)
    catalog(w, "items")
    p = catalog(w, "armor_shields")
    return up, down, weights() == sorted(weights(), reverse=True)


@S.case("price", "a price is always there; too little money = the warning colour and \"short by N\" on hover",
        (True, True, True))
def _():
    s, w = hero("c-price", coins=0)
    p = catalog(w, "weapons")
    it = p.table.item(row(p, "stiletto"), p.cols.index("price"))
    plain = p.table.item(row(p, "stiletto"), p.cols.index("name")).foreground().color().name()
    n = float(it.text().split()[0])                     # half a coin is a price too
    return bool(n), it.toolTip() == w.tr("catalog_col.missing", n=int(n) if n == int(n) else n), it.foreground().color().name() != plain


@S.case("short-training", "the Training tab says the price when there is not enough training (one rule: the command)",
        (True, "not_enough_training", True))
def _():
    s, w = hero("c-short", training=0)
    rich = hero("c-rich")[0]
    price, refusal = pu.offer(s, "buy_ability", "str")
    return price == pu.offer(rich, "buy_ability", "str")[0], refusal.reason, price > 0


@S.case("buttons", "the rare buttons are lines of \"More\"; the class card only on the classes tab; the id on hover in the "
        "editor mode", (True, False, True, "stiletto"))
def _():
    s, w = hero("c-buttons")
    p = catalog(w, "weapons")
    s.set_editor_mode(True)
    w.character_changed()
    kit.settle()
    in_menu = all(p.buttons[k] in p.menu.actions() for k in ("new_file", "export_file", "import_file", "reset"))
    on_weapons = p.buttons["class_card"].isVisibleTo(p)
    tip = p.table.item(row(p, "stiletto"), 0).toolTip()
    catalog(w, "classes")
    return in_menu, on_weapons, p.buttons["class_card"].isVisibleTo(p), tip


if __name__ == "__main__":
    sys.exit(S.run())
