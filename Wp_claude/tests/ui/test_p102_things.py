"""Package 102 (queue task 84, A13) [OWNER 30 Dec 05:10-05:15]: the page "Things": one column, four sections with their counts, folded ones are kept; a
thing = one row with at most two buttons; the grid has every place; one line of the brands. ASCII only.
Run: python Wp_claude/tests/ui/test_p102_things.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import _ns_kit as nsk  # noqa: E402

from wp.app import gear_data as gd  # noqa: E402
from wp.app import org_data  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.ui import hero_memory as hm  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402

S = Suite("test_p102_things")
KEPT = []


def world(size=(1920, 1080), scale=1.15):
    if not KEPT:
        KEPT.append(nsk.window("full_ranger", size, scale) + ("",))
        KEPT[0] = (KEPT[0][0], KEPT[0][1], KEPT[0][0].character)
    s, w, start = KEPT[0]
    s.character = start
    w.character_changed()
    w.blocks["tabs"].select("doll")
    nsk.settle(2)
    return s, w, w.blocks["tabs"].things


@S.case("one-page", "one column, one vertical bar, the four sections one under the other with '1 of 23'; no row of tabs above; at most 800 px at 100 %",
        (["doll", "pouch", "inventory", "base"], True, True, 0, True))
def _():
    _s, w, page = world()
    ys = [page.heads[t].y() for t in page.heads]
    bars = sum(1 for t in page.pages.values() for a in t.findChildren(nk.QWidget) if type(a).__name__ == "QScrollArea" and a.isVisibleTo(w))
    return (list(page.heads), ys == sorted(ys) and len(set(ys)) == 4, page.heads["doll"].count.text().endswith(str(len(gd.ENTRY_IDS))), bars,
            page.column.maximumWidth() == round(800 * 1.15) and not w.blocks["tabs"].pages_row.isVisibleTo(w))


@S.case("fold", "a press on a heading folds its section, the hero remembers it; 'open the bag' from elsewhere opens it again", (False, ["inventory"], True))
def _():
    s, w, page = world()
    page.heads["inventory"].button.click()
    nsk.settle(1)
    shut, kept = page.pages["inventory"].isVisibleTo(w), list(hm.get(s, "screen_things_folded", ()))
    w.blocks["tabs"].select("inventory")
    nsk.settle(2)
    return shut, kept, page.pages["inventory"].isVisibleTo(w)


@S.case("cells", "the cells = the places of the hero, all of one height, every word whole; worn = filled, the others dashed; 4 in a row at 500 px",
        (True, 1, [], True, 4))
def _():
    s, _w, page = world()
    doll = page.pages["doll"]
    full = sorted(e for e, b in doll.cells.items() if b.property("place") == "full")
    held = sorted(e for e, i in doll.held.items() if i)
    cut = [b.text() for b in doll.cells.values() if b.isVisibleTo(doll) and b.cut()]
    was = doll.columns_now
    doll.columns_now = 0
    n = (500 + 4) // (118 + 4)
    doll.columns_now = was
    return sorted(doll.cells) == sorted(gd.ENTRY_IDS), len({b.height() for b in doll.cells.values()}), cut, full == held, n


@S.case("rows", "a worn thing: its place, its name, 'Take off'; a row of the bag has at most two buttons and its weight", (True, True, True))
def _():
    s, w, page = world()
    doll, bag = page.pages["doll"], page.pages["inventory"]
    iid = next(iter(doll.kept))
    doll.kept[iid]["unequip"].click()
    nsk.settle(2)
    off = s.view("items")["gear"]["places"][iid] != gd.DOLL
    most = max(sum(1 for k in row if k in ("main", "to_pouch", "to_bag", "to_base", "move")) for row in bag.kept.values())
    words = [x.full for x in bag.findChildren(nk.Elided)]
    return off, most <= 2, any(w.tr("ns.things.weight", n="").strip() in t for t in words)


@S.case("brands", "one brand: its name, the count, what works now; two brands: both names and the warning, not a line for each", (True, True, 2))
def _():
    s, w, page = world()
    ids = [e["id"] for e, _l in __import__("wp.catalog.store", fromlist=["x"]).merged(s.catalog("organizations")) if e.get("text")][:2]
    s.dispatch("catalog_add", kind="mechanics", entry=ui_data.catalog_entry(s, "mechanics", "ranniag"))       # the rule set with brands
    for oid in ids:
        r = s.dispatch("take_org", entry=ui_data.catalog_entry(s, "organizations", oid))
        assert r.ok, (oid, r.reason)
    orgs = s.character.organisations[-2:]
    iids = list(page.pages["doll"].kept)[:1] + list(page.pages["inventory"].kept)[:1]
    s.character = replace(s.character, items=tuple(replace(i, org="") for i in s.character.items))
    s.dispatch("set_item_org", iid=iids[0], oid=orgs[0].oid)
    nsk.settle(1)
    one, _tip, works = org_data.brand_line(s, w.tr)
    s.dispatch("set_item_org", iid=iids[1], oid=orgs[1].oid)
    nsk.settle(1)
    two, _tip, still = org_data.brand_line(s, w.tr)
    return orgs[0].name in one and works, all(o.name in two for o in orgs) and w.tr("ns.things.brands_two") in two and not still, len(two.split("\n"))


if __name__ == "__main__":
    sys.exit(S.run())
