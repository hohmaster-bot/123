"""Package 93 5.6, in the window: the two prices of the common shop in the catalog, the filter "Shop"; the creation: the full price,
the seller, the food, the start fist of the rule set. Run: python Wp_claude/tests/ui/test_p93_shop_ui.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "core")]
import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
from PySide6.QtWidgets import QComboBox, QLabel, QPushButton  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.ui import creation_start  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p93_shop_ui")
SHOP = "rn_common"


def catalog(tag, rules="ranniag", kind="weapons"):
    s, w = strong(tag)
    s.character = replace(s.character, mechanics=replace(s.character.mechanics, mid=rules, chosen=True), coins=20)
    s.dispatch("set_character_name", name="Buyer")
    p = open_page(w, "catalogs").page
    p.types.setCurrentIndex([p.kind.itemData(i) for i in range(p.kind.count())].index(kind))
    kit.settle()
    return s, w, p


def choose(p, eid):
    row = next(i for i in range(p.table.rowCount()) if p.rows[i] is not None and p.rows[i].id == eid)
    p.table.selectRow(row)
    kit.settle()


words = lambda b: b.text().replace("\xa0", " ")


@S.case("two-prices", "the longsword: with the check 14, without it 21; each is one press and one undo; a brand has one button",
        ("14", "21", True, True, 6, 20, -1, 20, False))
def _():
    s, w, p = catalog("two")
    choose(p, "rn_longsword")
    buy, dear = p.buttons["buy"], p.buttons["buy_open"]
    out = [words(buy).split()[1], words(dear).split()[-2], "\u0434\u0438\u043f\u043b\u043e\u043c\u0430\u0442\u0438\u044f" in dear.toolTip(),
           not dear.isHidden()]
    for key in ("buy", "buy_open"):
        choose(p, "rn_longsword")
        p.press(key)
        out.append(s.character.coins)
        s.undo()
        out.append(s.character.coins)
    choose(p, "gacha_crossbow")
    return tuple(out) + (not dear.isHidden(),)


@S.case("filter", "the filter Shop shows the 33 goods; in Classic there is no such filter to see", (33, True))
def _():
    s, w, p = catalog("filter")
    box = p.field_boxes["shop"]
    box.setCurrentIndex(box.findData(SHOP))
    kit.settle()
    n = len({r.id for r in p.rows if r is not None})             # a thing of two groups stands under both
    s, w, p = catalog("classic", "classic")
    return n, p.field_boxes["shop"].isHidden()


@S.case("creation", "Ranniag from nothing: the fist of the shop, the seller, the full price, two foods bought beside three typed",
        ("rn_unarmed", True, True, 6.0, 5))
def _():
    s, w = strong("creation")
    win = creation_start.new_character(w)
    win.show()
    win.session.change(name="Hunter", rules="ranniag", money=20)
    kit.settle()
    page = win.pages[5]
    win.go(5)
    kit.settle()
    fist = next(i for i in win.session.character.items if i.iid == "unarmed").source.split(":")[1]
    who = next(b for b in page.findChildren(QComboBox) if b.property("focus_key") == "seller")
    who.setCurrentIndex(who.findData(SHOP))
    who.activated.emit(who.currentIndex())
    kit.settle()
    names = [x.text() for x in page.findChildren(QLabel) if x.objectName() == "row_label"]
    goods = "\u0414\u043b\u0438\u043d\u043d\u044b\u0439 \u043c\u0435\u0447" in names
    row = next(i for i, t in enumerate(t for t in page.found if t.seller == SHOP) if t.eid == "rn_longsword")
    next(b for b in page.findChildren(QPushButton) if b.property("focus_key") == "buy%d" % row).click()
    kit.settle()
    left = win.session.character.coins
    win.session.change(food={"count": 3, "weight_l": 0.0})
    page.kind = "items"
    page.refresh()
    for eid in ("rn_ration", "rn_food_day"):
        page.take("catalog_buy", next(t for t in page.found if t.eid == eid))
        kit.settle()
    got = win.session.character.food_count
    shown = any("\u043c\u0430\u0433\u0430\u0437\u0438\u043d" in x.text() for x in page.findChildren(QLabel))
    win.close()
    return fist, goods, shown, float(left), got


if __name__ == "__main__":
    sys.exit(S.run())
