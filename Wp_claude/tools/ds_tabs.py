"""Package 66, part C: the wireframes of the WORK AREA of the tabs Inventory, Consumables, Doll and Base (UI/WIREFRAMES.md;
what stands there today: UI/TABS_INVENTORY.md). Nothing here is wired into the program. The size of the area comes from
the layout spec (1366 and 1920), the items from the three characters (tools/demo_characters.py) through the same views
the tabs read. A dashed row is an example: no demo character has a consumable.

python Wp_claude/tools/ds_tabs.py -> Wp_claude/tests/ui_shots/ds_tab_<tab>_<width>[_<case>].png
Consumables: "consumables_a" = a filter of the Inventory tab, "consumables_b" = an own tab.
"""
import os
import sys
import tempfile

import ds_wireframes as dw

import demo_characters
from PySide6.QtGui import QPainter
from wp.app import gear_data as gd
from wp.app.session import Session
from wp.ui import gear_logic as gl
from wp.ui import layout_facts, layout_need as need, layout_spec as ls
from wp.ui import params_logic as pl

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests", "core"))
import wp_tmp  # noqa: E402,F401  one place for the temporary folders

TABS = ("inventory", "consumables_a", "consumables_b", "doll", "base")
CASES = ("clementine", "warrior", "heavy")
WIDE = {"inventory": CASES, "consumables_a": CASES[:1], "consumables_b": CASES[:1], "doll": CASES,
        "base": ("clementine", "heavy")}
SIZES = {1366: 768, 1920: 1080}
ROW, GROUP, PAD, GAP, BTN = 24, 20, 8, 6, 26
DETAIL_H, DETAIL_W, TWO_ZONES = 136, 360, 800      # from this width the card of the chosen item stands on the right
PLACES = (gd.HANDS, gd.DOLL, gd.POUCH, gd.BAG, gd.BASE)
MORE = " \u25be"


def gather(session):
    """What the tabs read today, of one character."""
    s, ch = session, session.character
    v = s.view("items")
    gear, ld = v["gear"], v["load"]
    f = layout_facts.facts(s)
    f["tr"] = dw.tr
    return {"facts": f, "gear": gear, "load": ld, "items": tuple(it for it in ch.items if gear["places"][it.iid] != gd.READY),   # unarmed is no bag item (69)
            "doll": gl.doll_rows(v),
            "cat": pl.load_category(ld["carried_l"], ld["light_max_l"], ld["heavy_max_l"]),
            "base": gl.base_rows(ch.items, gear)}


def area(facts, width):
    """(w, h, tab height) of the tab block of the layout spec at this window width."""
    got = ls.plan(width, SIZES[width], facts, dw.measure)
    _x, _y, w, h = got["rects"]["tabs"]
    return w, h, got


class Draw(object):
    """Collects the rectangles of one tab; every text wraps inside its own box."""

    def __init__(self, data, width, tab):
        self.d, self.tr, self.tab, self.out = data, dw.tr, tab, []
        self.w, self.h, self.got = area(data["facts"], width)
        self.l, self.r, self.b = PAD, self.w - PAD, self.h - PAD
        self.y = self._tab_row() + PAD

    def add(self, x, y, w, h, kind, text="", px=13, align="left"):
        self.out.append({"x": int(x), "y": int(y), "w": int(w), "h": int(h), "kind": kind, "text": str(text), "px": px,
                         "align": align, "lines": need.lines(str(text), px, max(1, w), dw.measure) if text else 0})

    def width(self, text, px=13):
        return dw.measure(text, px) + 16

    def _tab_row(self):
        p = self.got["ctx"]
        ids = list(ls.tabs(self.d["facts"], p.spec))
        here = {"consumables_a": "inventory", "consumables_b": "consumables"}.get(self.tab, self.tab)
        if here == "consumables":
            ids.insert(ids.index("inventory") + 1, here)
        if here not in need.tab_row(tuple(ids), self.w, p)[0]:
            ids.remove(here)                       # the open tab always stands in the row, also one from "More"
            ids.insert(0, here)
        shown, more = need.tab_row(tuple(ids), self.w, p)
        x, h = 4, p.s["tab"]
        for t in shown:
            text = self.tr("layout.tab.consumables") if t == "consumables" else self.tr("tab." + t)
            w = dw.measure(text, 13) + 2 * p.s["tab_pad"]
            self.add(x, 2, w, h - 4, "main" if t == here else "tab", text, 13, "center")
            x += w + p.s["tab_gap"]
        if more:
            self.add(x, 2, need.more_width(p), h - 4, "tab", self.tr("layout.block.more") + MORE, 13, "center")
        return h

    def flow(self, y, texts, chosen=-1, kind="button", right=0):
        """A row of buttons that wraps; returns the lower edge."""
        x, right = self.l, right or self.r
        for i, t in enumerate(texts):
            w = self.width(t)
            if x + w > right and x > self.l:
                x, y = self.l, y + BTN + 4
            self.add(x, y, w, BTN, "main" if i == chosen else kind, t, 13, "center")
            x += w + 4
        return y + BTN

    def counters(self, cells):
        """The counters of the tab: the number and its name (under it on a wide tab); a click = the sources."""
        if self.w < TWO_ZONES:
            self.y = self.flow(self.y, ["%s  %s" % c for c in cells], kind="cell") + GAP
            return
        w = (self.r - self.l - GAP * (len(cells) - 1)) // len(cells)
        for i, (name, value) in enumerate(cells):
            x = self.l + i * (w + GAP)
            self.add(x, self.y, w, 42, "cell")
            self.add(x + 4, self.y + 2, w - 8, 20, "number", value, 14, "center")
            self.add(x + 4, self.y + 22, w - 8, 18, "muted", name, 12, "center")
        self.y += 42 + GAP

    def card(self, it, main, place, zone, menus=("layout.tab.to", "layout.block.more")):
        """The chosen item: one main button, the rest under two menus (principles 1, 2 and 5)."""
        x, y, w, h = zone
        self.add(x, y, w, h, "work")
        if it is None:
            return
        name = it if isinstance(it, str) else it.name
        n = need.lines(name, 14, w - 2 * PAD, dw.measure)
        self.add(x + PAD, y + 4, w - 2 * PAD, 20 * n, "title", name, 14)
        top = y + 4 + 20 * n
        self.add(x + PAD, top, w - 2 * PAD, 18, "muted", place, 12)
        low = y + h - BTN - PAD
        self.add(x + PAD, top + 22, w - 2 * PAD, low - top - 22 - 24, "cell", self.tr("layout.tab.detail"), 12, "center")
        self.add(x + PAD, low - 22, w - 2 * PAD, 18, "muted", "\u2610 " + self.tr("gear.meets"), 13)
        at = x + PAD
        for i, t in enumerate([main] + [self.tr(k).replace(MORE, "") + MORE for k in menus]):
            bw = self.width(t)
            self.add(at, low, bw, BTN, "button" if i else "main", t, 13, "center")
            at += bw + 4

    def zones(self):
        """(right edge of the list, its lower edge, the place of the card)."""
        if self.w >= TWO_ZONES:
            return self.r - DETAIL_W - GAP, self.b, (self.r - DETAIL_W, self.y, DETAIL_W, self.b - self.y)
        return self.r, self.b - DETAIL_H - GAP, (self.l, self.b - DETAIL_H, self.r - self.l, DETAIL_H)

    def line(self, y, right, cells, chosen=False, dash=False):
        """One row of a list: the name left, the numbers right."""
        if chosen or dash:
            self.add(self.l, y, right - self.l, ROW - 2, "example" if dash else "cell")
        x = right - 6
        for text in reversed(cells[1:]):
            w = dw.measure(text, 13) + 6
            x -= w
            self.add(x, y, w, ROW - 2, "muted", text, 13, "right")
        self.add(self.l + 6, y, x - self.l - 10, ROW - 2, "text", cells[0], 13)


def litres(tr, n):
    return "%d %s" % (n, "L")


def main_action(it, place):
    """The one main button of the chosen item (the command the tab has today)."""
    if it.consumable or gl.usable(it):
        return "tabs_page.inventory.use"
    if place in (gd.HANDS, gd.DOLL):
        return "tabs_page.inventory.unequip"
    return "tabs_page.inventory.hands" if it.kind in ("weapon", "shield") else "tabs_page.inventory.equip"


def filters(d, tr, chosen):
    """The filter row with the counts; an empty filter is not shown (principle 4), the consumables are option A."""
    n = {p: sum(1 for it in d["items"] if d["gear"]["places"][it.iid] == p) for p in PLACES}
    out = [("all", tr("layout.tab.all"), len(d["items"])), ("worn", tr("layout.tab.worn"), n[gd.HANDS] + n[gd.DOLL])]
    out += [(p, tr("gear.place." + p), n[p]) for p in (gd.BAG, gd.POUCH, gd.BASE)]
    out.append(("consumables", tr("layout.tab.consumables"), sum(1 for it in d["items"] if it.consumable)))
    out = [x for x in out if x[2] or x[0] in ("all", chosen)]
    return [x[0] for x in out], ["%s %d" % x[1:] for x in out]


def counters_of(d, tr):
    ld, g = d["load"], d["gear"]
    return (("%s (%s)" % (tr("layout.tab.load"), tr("load." + d["cat"]).lower()), "%d / %d L" % (ld["carried_l"], ld["heavy_max_l"])),
            (tr("gear.place.pouch"), "%d / %d L" % tuple(g["pouch"][:2])),
            (tr("gear.place.base"), "%d / %d" % tuple(g["base"][:2])))


def inventory(d, only="all"):
    tr = d.tr
    d.counters(counters_of(d.d, tr))
    ids, texts = filters(d.d, tr, only)
    d.y = d.flow(d.y, texts + ["+ " + tr("tabs_page.inventory.new_item")], ids.index(only)) + GAP
    right, bottom, zone = d.zones()
    if only == "consumables":
        consumables(d, right, bottom, zone)
        return
    places = d.d["gear"]["places"]
    order = [it for p in PLACES for it in d.d["items"] if places[it.iid] == p]
    chosen, shown, y = order[0], 0, d.y
    lists = sum(1 for p in PLACES if any(places[it.iid] == p for it in order))
    foot = bottom if d.y + lists * GROUP + len(order) * ROW <= bottom else bottom - GROUP
    for place in PLACES:
        rows = [it for it in d.d["items"] if places[it.iid] == place]
        if not rows or y + GROUP + ROW > foot:
            continue
        d.add(d.l, y, right - d.l, GROUP, "muted", "%s \u00b7 %d" % (tr("gear.place." + place), len(rows)), 12)
        y += GROUP
        for it in rows:
            if y + ROW > foot:
                break
            cells = [it.name] + (["\u00d7%d" % it.quantity] if it.quantity > 1 else []) + ["%d L" % it.weight_l]
            d.line(y, right, cells, it is chosen)
            y, shown = y + ROW, shown + 1
    if shown < len(order):                         # nothing is hidden silently: the list scrolls and says so
        d.add(d.l, bottom - GROUP, right - d.l, GROUP, "muted", tr("layout.scroll", n=shown, all=len(order)), 12)
    place = places[chosen.iid]
    d.card(chosen, tr(main_action(chosen, place)), gl.place_text(tr, chosen, place), zone)


def consumables(d, right, bottom, zone):
    """The rows with their own button "Use" (one press in a fight); without any: three dashed examples."""
    tr = d.tr
    have = [(it.name, it.quantity, False) for it in d.d["items"] if it.consumable]
    have = have or [(tr("layout.tab.example", name=tr("layout.tab." + k)), n, True)
                    for k, n in (("potion", 3), ("scroll", 1), ("bomb", 2))]
    y, use, cell = d.y, tr("tabs_page.inventory.use"), tr("layout.tab.cell")
    bw, cw = d.width(use), d.width(cell)
    h = BTN + 4
    for name, n, example in have:
        if y + h > bottom:
            break
        d.add(d.l, y, right - d.l, h, "example" if example else "cell")
        d.add(d.l + 6, y, right - d.l - bw - cw - 60, h, "text", name, 13)
        d.add(right - bw - cw - 52, y, 40, h, "number", "\u00d7%d" % n, 14, "right")
        d.add(right - bw - cw - 6, y + 2, cw, BTN, "button", cell, 13, "center")
        d.add(right - bw - 2, y + 2, bw, BTN, "main", use, 13, "center")
        y += h + 4
    d.card(have[0][0], use, tr("gear.place.pouch"), zone)


def consumables_a(d):
    inventory(d, "consumables")


def consumables_b(d):
    d.counters(counters_of(d.d, d.tr)[1:2])
    right, bottom, zone = d.zones()
    consumables(d, right, bottom, zone)


def doll(d):
    tr, rows = d.tr, d.d["doll"]
    names = {it.iid: it.name for it in d.d["items"]}
    hands = [r for r in rows if r[0] in gd.HAND_ENTRIES]
    worn = [r for r in rows if r[0] not in gd.HAND_ENTRIES]
    wide = d.w >= TWO_ZONES
    right = d.r - DETAIL_W - GAP if wide else d.r
    cols = 3 if wide else 2
    cw = (right - d.l - GAP * (cols - 1)) // cols
    ch = 44 if wide else 25

    def slot(x, y, entry, iid, w, ch=ch):
        text, name = tr("slot." + entry), names.get(iid, "")
        d.add(x, y, w, ch - 3, "cell" if name else "work")
        if wide:
            d.add(x + 6, y + 2, w - 12, 18, "muted", text, 12)
            d.add(x + 6, y + 20, w - 12, 18, "text", name or tr("gear.empty_slot"), 13)
        else:
            tw = dw.measure(text, 12) + 4
            d.add(x + 4, y, tw, ch - 3, "muted", text, 12)
            if name:
                d.add(x + 6 + tw, y, w - tw - 10, ch - 3, "text", name, 12)

    for i, (entry, iid) in enumerate(hands):                  # the hands first: they change in a fight
        w = (right - d.l - GAP) // 2
        slot(d.l + i * (w + GAP), d.y, entry, iid, w, ch if wide else ch + 13)      # a long name takes two lines
    y0 = d.y + ch + (0 if wide else 13) + GAP
    half = (len(worn) + 1) // 2
    for i, (entry, iid) in enumerate(worn):
        col = i // half
        x = d.l + (cols - 1 if col else 0) * (cw + GAP)
        slot(x, y0 + i % half * ch, entry, iid, cw)
    if wide:
        d.add(d.l + cw + GAP, y0, cw, half * ch - 3, "work", tr("layout.tab.figure"), 13, "center")
    lost = [it.name for it in d.d["items"] if it.equipped and not it.in_hands and it.iid not in {r[1] for r in rows}]
    if lost:                                       # worn, but its card names no slot: said here, not lost
        low = y0 + half * ch + 2
        d.add(d.l, low, right - d.l, 18, "text", "\u26a0 " + tr("layout.tab.no_slot", list=", ".join(lost)), 12)
        y0 += 20
    bag = [it.name for it in d.d["items"] if d.d["gear"]["places"][it.iid] == gd.BAG]
    if wide:
        x, y, w = d.r - DETAIL_W, d.y, DETAIL_W
        d.add(x, y, w, d.b - y, "work")
        d.add(x + PAD, y + 4, w - 2 * PAD, 20, "title", tr("slot." + worn[0][0]), 14)
        d.add(x + PAD, y + 28, w - 2 * PAD, 18, "muted", tr("layout.tab.fits"), 12)
        d.add(x + PAD, y + 48, w - 2 * PAD, 30, "example", tr("layout.tab.drop_here"), 12, "center")
        d.add(x + PAD, y + 88, w - 2 * PAD, 18, "muted", tr("layout.tab.others"), 12)
        for i, name in enumerate(bag):
            d.add(x + PAD, y + 108 + i * ROW, w - 2 * PAD, ROW - 2, "cell", name, 13)
        at, low = x + PAD, d.b - BTN - PAD
    else:
        at, low = d.l, d.b - BTN
        d.add(d.l, y0 + half * ch + 2, right - d.l, 18, "muted", "%s: %s" % (
            tr("layout.tab.others"), ", ".join(bag)) if bag else tr("layout.tab.others"), 12)
        d.out[-1]["h"] = 18 * d.out[-1]["lines"]
    for i, key in enumerate(("layout.tab.pick", "tabs_page.doll.take_off")):
        bw = d.width(tr(key))
        d.add(at, low, bw, BTN, "button" if i else "main", tr(key), 13, "center")
        at += bw + 4


def base(d):
    tr, g = d.tr, d.d["gear"]
    cells = [(tr("gear.place.base"), "%d / %d" % tuple(g["base"][:2]))]
    if g["tower"][0] or g["tower"][1]:
        cells.append((tr("layout.tab.tower"), "%d / %d" % tuple(g["tower"][:2])))
    d.counters(cells)
    right, bottom, zone = d.zones()
    y, rows = d.y, d.d["base"]
    for key, some in (("layout.tab.base_bonus", [it for it in rows if it.base_buff]),
                      ("layout.tab.base_stuff", [it for it in rows if not it.base_buff])):
        if not some:
            continue
        d.add(d.l, y, right - d.l, GROUP, "muted", tr(key), 12)
        y += GROUP
        for it in some:
            d.line(y, right, [it.name, "%d" % it.base_slot_cost], it is rows[0])
            y += ROW
    if not rows:
        d.add(d.l, y, right - d.l, 36, "muted", tr("layout.tab.empty_base"), 13)
    d.flow(bottom - BTN - 2, [tr("tabs_page.base.new_base_item")], right=right)
    if rows:
        d.card(rows[0], tr("tabs_page.base.take"), tr("gear.place.base"), zone, ("layout.block.more",))


PAINT = {"inventory": inventory, "consumables_a": consumables_a, "consumables_b": consumables_b, "doll": doll, "base": base}


def items(data, width, tab):
    """(rectangles, width, height) of one tab."""
    d = Draw(data, width, tab)
    PAINT[tab](d)
    return d.out, d.w, d.h


def sessions(folder):
    dw.app()                                       # the fonts need the application first
    out = {}
    for cid in CASES:
        s = Session(os.path.join(folder, cid, "c"), os.path.join(folder, cid, "s"))
        s.character = dict(demo_characters.CASES)[cid]()
        s.settings("hint_dismiss", hint_id=layout_facts.HINT)
        out[cid] = gather(s)
    return out


def picture(parts):
    """One or several tabs side by side, every one with the name of the character and the size."""
    w, h, head = sum(p[2] for p in parts) + 12 * (len(parts) - 1), max(p[3] for p in parts), 38
    pm = dw.canvas(w, h + head)
    p, x = QPainter(pm), 0
    for name, its, pw, ph in parts:
        p.save()
        p.translate(x, 0)
        dw.paint(p, {"kind": "muted", "x": 4, "y": 0, "w": pw - 8, "h": head, "text": "%s  %d\u00d7%d" % (name, pw, ph),
                     "px": 13, "align": "left"})
        p.translate(0, head)
        dw.frame(p, 0, 0, pw, ph, dw.BLOCK)
        for it in its:
            dw.paint(p, it)
        p.restore()
        x += pw + 12
    p.end()
    return pm


def main():
    with tempfile.TemporaryDirectory() as folder:
        data = sessions(folder)
        for tab in TABS:
            parts = [(data[c]["facts"]["name"],) + items(data[c], 1366, tab) for c in CASES]
            print(dw.save(picture(parts), "ds_tab_%s_1366.png" % tab))
            for c in WIDE[tab]:
                pm = picture([(data[c]["facts"]["name"],) + items(data[c], 1920, tab)])
                print(dw.save(pm, "ds_tab_%s_1920_%s.png" % (tab, c)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
