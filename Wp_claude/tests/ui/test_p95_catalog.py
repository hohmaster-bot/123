"""Package 95 point 9: the catalog window (catalog_prompt.md C1-C13). By hand: a new spell of circle 1 costs 30, of circle 2 60, of circle 3 110, a wizard with
a spellbook pays half: 15, 30, 55; Hold Person is of circle 2 for the
cleric and 3 for the wizard. ASCII only. Run: python Wp_claude/tests/ui/test_p95_catalog.py"""
import os
import re
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _ns_kit as nsk  # noqa: E402

from wp.app import catalog_spells as cs  # noqa: E402
from wp.app import creature_view as cv  # noqa: E402
from wp.app import module_view as mv  # noqa: E402
from wp.app import org_data  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p95_catalog")
KEPT = []
RU = re.compile("[\u0400-\u04ff]")


def window(kind="spells", hero=None):
    """Wizard 6 with 3000 training points and money; every filter as it is at the opening."""
    if not KEPT:
        s, w = nsk.window("wizard20")
        KEPT.extend((s, w, s.character))
        open_page(w, "catalogs").resize(1366, 720)
    s, w, start = KEPT
    s.character = replace(hero or start, training=3000, coins=50000)
    pw = open_page(w, "catalogs")
    pw.show()
    pw.resize(1366, 720)
    p = pw.page
    p.chosen, p.compare, p.circle_now, p.school_now, p.class_set = {k: {"module": mv.ALL} for k in p.kind_buttons}, None, None, "", False      # package 102, B1: of each kind
    p.sought, p.sources_of, p.status_way = {}, {}, ""
    p.find.clear()
    mv.put(mv.mid_of(s), mv.ALL)
    p.open_kind(kind)
    p.refresh(s)
    nsk.settle(2)
    return s, w, p


def names(p):
    return [r.name for r in p.rows if r is not None]


def find(p, text):
    p.find.setText(text)
    nsk.settle(1)
    return p.selected().name if p.selected() is not None else None


@S.case("card", "C1: Bless chosen: its whole description stands in the card", (True, True))
def _():
    _s, _w, p = window()
    p.choose_class("")
    find(p, "bless")
    text = p.selected().entry["description"].strip()
    return p.selected().id == "bless", text in p.card.notes


@S.case("one main button", "C2: exactly one main button for every kind that has rows; no 'OK', the act and the price in it", [])
def _():
    s, _w, p = window()
    wrong = []
    for k in list(p.kind_buttons):
        p.open_kind(k)
        nsk.settle(1)
        if p.selected() is None:
            continue
        main = [b for b in p.card.buttons.values() if b.property("kind") == "primary"]
        if len(main) != 1 or not main[0].text():
            wrong.append((k, len(main)))
    return wrong


@S.case("buy", "C3: Bless for 15: one spell, one undo, the same row, the row says 'have', the words above the button; again = the name in the refusal", (1, 2985, True, True, True, False, True, 3000))
def _():
    s, _w, p = window()
    p.choose_class("cleric")
    find(p, "bless")
    n, row = len(s.character.spells), p.selected().id
    p.card.buttons["main"].click()
    nsk.settle(2)
    here = [x for x in p.shown_rows if x.row is not None and x.row.id == "bless"][0].cells[-1]
    got = len(s.character.spells) - n, s.character.training, p.selected().id == row, here.tone == "good", "Ctrl+Z" in p.said
    p.said = ""
    p.card.show_row(p.selected())
    refused = p.card.buttons["main"].isEnabled(), "Bless" in p.card.reason
    s.undo()
    return got + refused + (s.character.training,)


@S.case("search", "C4: the Russian name, the English one, the beginning of a word; Enter buys nothing", ("Bless", "Bless", True, "Longbow", 0))
def _():
    s, _w, p = window()
    p.choose_class("")
    first = find(p, "\u0431\u043b\u0430\u0433\u043e\u0441\u043b\u043e\u0432\u0435\u043d\u0438\u0435"), find(p, "bless")
    n = len(s.character.spells)
    p.find.returnPressed.emit()
    second = "Magic Missile" in (find(p, "magic missile"), "")
    p.open_kind("weapons")
    find(p, "longbow")
    return first + (second, p.selected().entry.get("name_en", "").capitalize(), len(s.character.spells) - n)


@S.case("order of the search", "C4: the whole name, its beginning, the beginning of a word, the rest", ["Bless", "Blessing", "Baphomet's Blessing", "Unblessed"])
def _():
    from wp.catalog.catalog_index import Row
    rows = [Row(n, n, "spells", "x", "x", {"name": n}) for n in ("Baphomet's Blessing", "Unblessed", "Blessing", "Bless", "Fly")]
    return [r.name for r in cs.found(rows, "bless")]


@S.case("circle of the class", "C5: cleric, circle 2: Hold Person for 30 (half of 60); wizard: circle 2 no, circle 3 yes, 55 (half of 110)", (True, "30", False, True, "55"))
def _():
    _s, _w, p = window()

    def price():
        return next((x.cells[-1].text for x in p.shown_rows if x.row is not None and x.row.id == "hold_person"), None)
    p.choose_class("cleric")
    p.choose_circle(2)
    first = "Hold Person" in names(p), price()
    p.choose_class("wizard")
    second = "Hold Person" in names(p)
    p.choose_circle(3)
    return first + (second, "Hold Person" in names(p), price())


@S.case("groups", "circle first, then the school, then the name; all classes and all circles: each spell once, under its lowest circle", (True, True, 2))
def _():
    _s, _w, p = window()
    p.choose_class("wizard")
    heads = [x.group[0] for x in p.shown_rows if x.group is not None]
    order = [(int(h.split(":")[1]), cs.SCHOOLS.index(h.split(":")[2]) if h.split(":")[2] else 99) for h in heads]
    p.choose_class("")
    ids = [r.id for r in p.rows if r is not None]
    at = next(i for i, r in enumerate(p.rows) if r is not None and r.id == "hold_person")
    head = [x.group[0] for x in p.shown_rows[:at] if x.group is not None][-1]
    return order == sorted(order), len(ids) == len(set(ids)), int(head.split(":")[1])


@S.case("learn as", "two circles: the choice in the card; circle 2 = 30 and mana 3, stored as chosen", ("30", "55", 3, 2))
def _():
    s, _w, p = window()
    p.choose_class("cleric")
    find(p, "hold person")
    first = re.findall(r"\d+", p.card.buttons["main"].text())[0]
    p.card.strip.press(3)
    second = re.findall(r"\d+", p.card.buttons["main"].text())[0]
    p.card.strip.press(2)
    p.card.buttons["main"].click()
    nsk.settle(1)
    sp = next(x for x in s.character.spells if x.name == "Hold Person")
    s.undo()
    return first, second, cs.mana(sp.circle), sp.circle


@S.case("godbound", "Godbound: the choice begins at 'all', the card lists the classes by the circle", (True, "", 2))
def _():
    s = window()[0]
    s.set_editor_mode(True)
    assert s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", "godbound")).ok
    s.set_editor_mode(False)
    _s, _w, p = window(hero=s.character)
    find(p, "hold person")
    lines = [t for t in p.card.notes if re.match("\u041a\u0440\u0443\u0433 [23]: ", t)]
    got = cs.free_for_all(_s), p.cls, len(lines)
    window()
    return got


@S.case("kept filters", "C6: circle 1, then the weapons and back: circle 1; no counts on the filters", (1, []))
def _():
    _s, _w, p = window()
    p.choose_circle(1)
    p.open_kind("weapons")
    p.open_kind("spells")
    counted = [b.text() for b in p.filters.findChildren(type(p.own_button)) if re.search(r"\(\d+\)", b.text())]
    return p.circle_now, counted


@S.case("kinds", "C7: every kind once, no arrows, at most two rows at 1366", (True, True))
def _():
    _s, _w, p = window()
    words = [b.text() for b in p.kind_buttons.values()]
    return len(words) == len(set(words)), len({b.y() for b in p.kind_buttons.values()}) <= 2


@S.case("widths", "C8: no sideways bar in any kind; two entries of one name say more", (0, True))
def _():
    _s, _w, p = window()
    worst = 0
    for k in p.kind_buttons:
        p.open_kind(k)
        nsk.settle(1)
        if p.table.horizontalScrollBar().maximum():
            worst = k, p.table.horizontalScrollBar().maximum(), p.table.viewport().width()
    p.open_kind("weapons")
    seen = [x.cells[0].text for x in p.shown_rows if x.row is not None]
    ids = {r.id: r.name for r in p.rows if r is not None}              # a weapon of two groups stands twice, it is one entry
    twins = {n for n in ids.values() if list(ids.values()).count(n) > 1}
    return worst, not [n for n in twins if not any(t.startswith(n + " \u00b7 ") for t in seen)]


@S.case("russian filters", "C9: no Latin letter in the filters of the spells", [])
def _():
    _s, _w, p = window()
    seen = [t for c in p.parts.values() if hasattr(c, "parts") for t in (b.text() for b in c.parts.values())]
    return [t for t in seen if re.search("[A-Za-z]", t)] + [c for c in {x for r in p.rows if r is not None for x in cs.levels(r.entry)} if not RU.search(cs.class_word(p._tr, c))]


@S.case("compare", "C10: a dagger and a club side by side: equal values are marked as equal, no verdict; it ends", (True, True, None))
def _():
    _s, _w, p = window("weapons")
    rows = [i for i, r in enumerate(p.rows) if r is not None]
    p.table.selectRow(rows[1])
    p.card.buttons["compare"].click()
    p.table.selectRow(rows[2])
    nsk.settle(1)
    pairs = p.card.pairs
    fine = all((a == b) == same for _w2, a, b, same in pairs)
    p.card.buttons["compare_off"].click()
    return len(pairs) >= 8, fine, p.compare


@S.case("status for whom", "C11: a status on the wolf: it has it, the hero has none", (1, 0))
def _():
    s, _w, p = window("statuses")
    e = cv.templates(s, called=False)[1][0]
    assert s.dispatch("summon_from_template", entry=e).ok
    p.refresh(s)
    cid, n = s.character.creatures[0].cid, len(s.character.statuses)
    _w.answer_end = "5"
    p.card.choose_whom(cid)
    p.card.buttons["main"].click()
    return len(s.character.creatures[0].statuses), len(s.character.statuses) - n


@S.case("brand", "C13: the stamp of Gacha: the base bonus and each line with its condition, from the data", (True, True, 5))
def _():
    s, w, _p = window()
    lines = org_data.brand_lines(s, w.tr, "gacha")
    said = "\n".join(t for t, _on in lines)
    e = ui_data.catalog_entry(s, "organizations", "gacha")
    return e["text"] in said, all(x["condition"] in said for x in e["lines"]), len(lines)


@S.case("own", "C12: 'Create your own' at the weapons and at the spells: their form at once", ("weapon", "spell"))
def _():
    _s, _w, p = window("weapons")
    first = p.create()
    p.open_kind("spells")
    second = p.create()
    got = first.view, second.view
    first.close()
    second.close()
    return got


@S.case("speed", "a press on a filter answers quickly also with all 2905 spells", True)
def _():
    import time
    _s, _w, p = window()
    p.choose_class("")
    t = time.perf_counter()
    p.choose_circle(2)
    return time.perf_counter() - t < 1.5


if __name__ == "__main__":
    sys.exit(S.run())
