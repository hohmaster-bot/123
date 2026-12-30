"""Package 95.3: the things of the new screen: the doll from head to foot, the bag, the unload and the base as rows with one main button. By hand:
a bow in both hands, a sword and an armor in the bag; 23 places. ASCII only. Run: python Wp_claude/tests/ui/test_p95_things.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import gear_data as gd  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.ui import ns_things as nt  # noqa: E402

S = Suite("test_p95_things")
KEPT = []


def ranger(tab):
    """The ranger with a bow in his hands, a sword, a leather armor and three potions; the tab is open."""
    if not KEPT:
        s, w = nsk.window("full_ranger")
        KEPT.extend((s, w, s.character))
    s, w, start = KEPT
    s.character = start
    potion = next(e for e in ui_data.catalog_all(s, "items") if e.get("consumable") and (e.get("on_use") or e.get("on_use_status")))
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "items", potion["id"])).ok
    w.blocks["tabs"].select(tab)
    w.character_changed()
    nsk.settle(2)
    return s, w, w.blocks["tabs"].pages[tab], next(i for i in s.character.items if i.name == potion["name"])


def armor(s):
    slots = s.view("items")["gear"]["slots"]
    return next(i for i in s.character.items if slots[i.iid] == "armor")


@S.case("doll", "every place at once, once, in five parts; one bar for the whole page of the things (package 102, A13); the bow in both hands", (True, len(gd.ENTRY_IDS), True, 2))
def _():
    s, _w, p, _x = ranger("doll")
    placed = [e for _part, es in nt.BODY for e in es]
    held = [e for e in gd.HAND_ENTRIES if p.held.get(e)]
    return sorted(placed) == sorted(gd.ENTRY_IDS), len(p.cells), p.area is _w.blocks["tabs"].things.area, len(held)


@S.case("change", "a press on an empty place lists what fits, a choice puts it on; on a filled one: take off", (True, "", True))
def _():
    s, _w, p, _x = ranger("doll")
    a = armor(s)
    p.cells["armor"].click()
    next(do for text, do in p.choices.items() if a.name in text).trigger()
    nsk.settle(1)
    on = p.held.get("armor") == a.iid
    p.cells["armor"].click()
    next(do for text, do in p.choices.items() if a.name in text).trigger()
    nsk.settle(1)
    return on, p.held.get("armor", ""), p.cells["armor"].property("place") == "empty"


@S.case("main", "one main button by the kind: a sword goes into the hand, an armor is put on; the ones that can be used stand first", (["\u041d\u0430\u0434\u0435\u0442\u044c", True], True))
def _():
    s, _w, p, _x = ranger("inventory")
    a = armor(s)
    words = p.kept[a.iid]["main"].text()
    p.kept[a.iid]["main"].click()
    nsk.settle(1)
    worn = s.view("items")["gear"]["places"][a.iid] == gd.DOLL
    ranked = [("main" in k) for k in p.kept.values()]
    return [words, worn], ranked == sorted(ranked, reverse=True)


@S.case("count", "the arrows change the number of a thing in the unload, 'Use' uses it; the tab says how full it is", (1, True, True))
def _():
    s, w, p, x = ranger("pouch")
    if x.iid not in p.kept:
        assert s.dispatch("move_item", iid=x.iid, place=gd.POUCH).ok
        w.character_changed()
        nsk.settle(1)
    now = lambda: s.view("items")["gear"]["charges"][x.iid][0]
    n = now()
    p.kept[x.iid]["count"].plus.click()
    nsk.settle(1)
    return now() - n, "main" in p.kept[x.iid], " " in w.blocks["tabs"].things.heads["pouch"].count.text()


@S.case("base", "'+ From the bag' lists what may lie here; a sword put to the base has 'Take', which brings it back", (True, "\u0417\u0430\u0431\u0440\u0430\u0442\u044c", gd.BAG))
def _():
    s, w, p, _x = ranger("base")
    a = armor(s)
    p.low_buttons["from_bag"].click()
    there = a.iid in w.card.buttons
    w.card.buttons[a.iid].click()
    nsk.settle(1)
    words = p.kept[a.iid]["main"].text()
    p.kept[a.iid]["main"].click()
    nsk.settle(1)
    return there, words, s.view("items")["gear"]["places"][a.iid]


@S.case("width", "no page of the things is wider than its column", [])
def _():
    out = []
    for t in ("doll", "pouch", "inventory", "base"):
        _s, w, p, _x = ranger(t)
        area = w.blocks["tabs"].areas[t]
        if area.horizontalScrollBar().maximum() or w.expanded:
            out.append((t, area.horizontalScrollBar().maximum(), w.expanded))
    return out


@S.case("find", "the search of the bag", (1, True))
def _():
    s, _w, p, _x = ranger("inventory")
    a = armor(s)
    p.find.setText(a.name)
    nsk.settle(1)
    got = len(p.kept), a.iid in p.kept
    p.find.clear()
    return got


@S.case("pdf", "95.8: the button of the sheet writes a PDF of one or two A4 pages; no place chosen = nothing", (0, True, True, True))
def _():
    from wp.ui import sheet_pdf
    from wp.ui.sheet_window import open_sheet
    s, w, _p, _x = ranger("doll")
    dlg = open_sheet(w)
    w.answer_path = ""
    first = sheet_pdf.ask(w)
    path = os.path.join(nsk.TMP, "sheet.pdf")
    w.answer_path = path
    dlg.pdf.click()
    with open(path, "rb") as f:
        head = f.read(5)
    text = sheet_pdf.html(s, w.tr)
    return first, head == b"%PDF-", sheet_pdf.save(s, w.tr, path) in (1, 2), "char_sheet." not in text and "<b>" in text


if __name__ == "__main__":
    sys.exit(S.run())
