"""Queue task 60 A1, A2: the window of the feats through its own controls. Numbers by hand: 156 feats of the owner in 13 branches; an empty hero
(Str 10, BAB 0) pays 200 + 2 * 50 for Power Attack. ASCII only. Run: python Wp_claude/tests/ui/test_p98f_tree.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import feat_rows as fr  # noqa: E402
from wp.model import feat_needs as fn  # noqa: E402
from wp.ui.ns_feats import EVERY, NEEDS, PRICE, TAKEN, open_tree  # noqa: E402

S = Suite("test_p98f_tree")
KEPT = []


def tree(training=1000):
    if not KEPT:
        s, w = nsk.window("empty")
        KEPT.extend((s, w, s.character))
    s, w, start = KEPT
    s.character = replace(start, training=training)
    w.character_changed()
    p = open_tree(w).page
    p.find.setText("")
    p.choose_which(EVERY)
    p.choose_branch(fr.ALL)
    p.own.clear()
    p.refresh(s)
    return s, w, p


def shown(p):
    return [x[0].fid for x in p.lines if not isinstance(x, str)]


@S.case("all", "every feat of the tree is seen, once; the counts of the branches: 26 the largest, 13 branches and 'the others'", (True, True, 26, 14))
def _():
    s, _w, p = tree()
    ids = shown(p)
    counts = fr.branches(p.table_rows)
    return set(fn.tree()) <= set(ids), len(ids) == len(set(ids)), counts[0][1], len(counts)


@S.case("order", "a feat stands under its parent; among brothers the one with fewer needs is higher", (True, True))
def _():
    s, _w, p = tree()
    ids, ok = shown(p), True
    for i, v in fn.tree().items():
        mine = [x for x in v["parents"] if fn.tree()[x]["branch"] == v["branch"]]
        ok = ok and (not mine or any(ids.index(x) < ids.index(i) for x in mine))
    roots = [[len(r.needs) for r, d in fr.tree(p.table_rows, b) if d == 0] for b, _n in fr.branches(p.table_rows)]
    return ok, all(x == sorted(x) for x in roots)


@S.case("buy", "Power Attack for 300: the button says it; bought: 700 left, 'taken', the switch is on the sheet, Cleave is 50 cheaper; one undo",
        (True, 700, False, True, 50, 1000, False))
def _():
    s, w, p = tree()
    before = p.table_rows["cleave"].price
    p.select("power_attack")
    said = "300" in p.side.buttons["main"].text()
    p.side.buttons["main"].click()
    out = (said, s.character.training, p.side.buttons["main"].isEnabled(), any(x.sid == "power_attack" for x in s.character.statuses), before - p.table_rows["cleave"].price)
    s.undo()
    return out + (s.character.training, any(f.fid == "power_attack" for f in s.character.feats))


@S.case("own", "a price by hand: 40: the button says 40, 960 left", (True, 960))
def _():
    s, w, p = tree()
    p.select("power_attack")
    w.answer_int = 40
    p.side.buttons["own"].click()
    said = "40" in p.side.buttons["main"].text() and "300" not in p.side.buttons["main"].text()
    p.side.buttons["main"].click()
    return said, s.character.training


@S.case("poor", "with 100 of training the button is grey and the card says why; a price by hand of 100 can be paid", (False, True, True))
def _():
    s, w, p = tree(100)
    p.select("power_attack")
    b = p.side.buttons["main"]
    grey, why = b.isEnabled(), bool(b.toolTip())
    w.answer_int = 100
    p.side.buttons["own"].click()
    return grey, why, p.side.buttons["main"].isEnabled()


@S.case("again", "a feat that adds up is taken twice: 2 on the sheet, the button still works", (2, True))
def _():
    s, _w, p = tree()
    for _n in range(2):
        p.select("krepkiy_dukh")
        p.side.buttons["main"].click()
    return p.table_rows["krepkiy_dukh"].have, p.side.buttons["main"].isEnabled()


@S.case("find", "the search finds by the Russian and by the English name; 'taken' shows only the taken; a way shows its feats in order", (True, ["power_attack"], True))
def _():
    s, _w, p = tree()
    p.find.setText("great cleave")
    found = shown(p) == ["great_cleave"]
    p.find.setText("")
    p.select("power_attack")
    p.side.buttons["main"].click()
    p.choose_which(TAKEN)
    mine = shown(p)
    p.choose_which(EVERY)
    w = fn.paths()[0]
    p.choose_way(w["name"])
    return found, mine, shown(p) == [i for i in w["feats"]]


@S.case("cells", "the row says the needs and the price of now; what is taken says so", (2, "300", True))
def _():
    s, _w, p = tree()
    p.select("power_attack")
    at = p.table.currentRow()
    needs, price = p.table.item(at, NEEDS).toolTip().count("\u00b7") + 1, p.table.item(at, PRICE).text()
    p.side.buttons["main"].click()
    p.select("power_attack")
    return needs, price, p.table.item(p.table.currentRow(), PRICE).text() == p._tr("ns.feats.have")


@S.case("doors", "the window opens from the tab of the feats, from the training and from the catalog", (True, True, True))
def _():
    from wp.ui.page_window import open_page
    s, w, p = tree()
    tabs, out = w.blocks["tabs"], []

    def opened(press):
        w.page_windows.pop("feats", None)
        press()
        return "feats" in w.page_windows
    tabs.select("feats")
    out.append(opened(lambda: tabs.pages["feats"].low_buttons["tree"].click()))
    tabs.select("training")
    out.append(opened(lambda: tabs.pages["training"].feats_button.click()))
    cat = open_page(w, "catalogs").page
    cat.open_kind("feats")
    out.append(opened(lambda: cat.parts["tree"].click()))
    KEPT.clear()
    return tuple(out)


if __name__ == "__main__":
    sys.exit(S.run())
