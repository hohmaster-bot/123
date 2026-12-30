"""Package 102 (queue task 84, B1, B5): every tab of the catalog shows its rows when it is opened first; its source, module and search are its own; 0 rows
because of a filter are explained; the statuses of the spells. ASCII only. Run: python Wp_claude/tests/ui/test_p102_catalog.py"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import _ns_kit as nsk  # noqa: E402

from wp.app import module_view as mv  # noqa: E402
from wp.app import race_words  # noqa: E402
from wp.app import status_add as sa  # noqa: E402
from wp.app import status_names  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p102_catalog")


def page():
    s, w = nsk.window("rn_ranger", (1920, 1080), 1.0)
    return s, w, open_page(w, "catalogs").page


def count(p):
    return sum(1 for r in p.rows if r is not None)


@S.case("first", "every kind opened first shows what the index gives for the filters that are seen (the statuses: the common ones); none is empty but told so", ([], []))
def _():
    s, _w, p = page()
    empty, other = [], []
    for kind in list(p.kind_buttons):
        p.open_kind(kind)
        if kind in ("", "spells"):
            continue
        rows = ui_data.catalog_index(s, ui_data.ALL, kind, fields={"module": mv.HERE} if "module" in p.parts else {})["rows"]
        if kind == "statuses":
            rows = [r for r in rows if status_names.fits(r.entry, status_names.COMMON)]
        folded = any(g for g in p.groups if g)
        if not count(p) and not folded:
            empty.append(kind)
        if not folded and count(p) != len(rows):
            other.append((kind, count(p), len(rows)))
    return empty, other


@S.case("own-filters", "a search and a module in one tab do not empty another; back in the first tab they are there again", (True, True, "zzz", 0))
def _():
    _s, _w, p = page()
    p.open_kind("summon_templates")
    before = count(p) or len(p.rows)
    p.open_kind(ui_data.PACKS)
    p.find.setText("zzz")
    p.open_kind("summon_templates")
    after, clean = count(p) or len(p.rows), p.find.text() == ""
    p.open_kind(ui_data.PACKS)
    return after == before, clean, p.find.text(), count(p)


@S.case("explained", "0 rows because of a filter: one line names it, 'Reset the filters' brings the rows back", (True, True, True, False))
def _():
    _s, _w, p = page()
    p.open_kind("skills")
    p.find.setText("zzz")
    said = not p.nothing.isHidden(), "zzz" in p.nothing_text.text()
    p.reset_button.click()
    return said + (len(p.rows) > 0, not p.nothing.isHidden())


@S.case("statuses", "B5: 'Common' at the start, 'Of spells' the others; Bless by its English name with the Russian one behind it, found by both; the card says what "
        "it changes", (True, True, True, True))
def _():
    s, w, p = page()
    p.open_kind("statuses")
    common = all(not status_names.spell(r.entry) for r in p.rows if r is not None)
    p.choose_status_way(status_names.SPELL)
    of_spells = all(status_names.spell(r.entry) for r in p.rows if r is not None)
    entry = ui_data.catalog_entry(s, "statuses", "bless") or next(e for e, _l in cs.merged(s.catalog("statuses")) if e.get("name_en") == "Bless")
    found = []
    for text in ("Bless", entry["name"]):
        p.find.setText(text)
        found.append(any(r is not None and r.name == "Bless \u00b7 " + entry["name"] for r in p.rows))
    p.pick_first()
    row = next(r for r in p.rows if r is not None and r.id == entry["id"])
    p.table.selectRow(p.rows.index(row))
    told = status_names.what(entry) in p.card.notes
    also = any(n == "Bless \u00b7 " + entry["name"] for _k, n, _t, _e, _s in sa.rows(s, sa.CATALOG, "Bless"))
    return common, of_spells, all(found), told and also


@S.case("ids", "every id of the words of the statuses and of the facts of the races is in the catalog", ([], []))
def _():
    have = {k: {e["id"] for e in cs.load_shipped(k).entries} for k in ("statuses", "race_abilities")}
    with open(status_names.PATH, encoding="utf-8") as f:
        words = json.load(f)
    return [i for i in words if i not in have["statuses"]], [i for i in race_words.facts() if i not in have["race_abilities"]]


if __name__ == "__main__":
    sys.exit(S.run())
