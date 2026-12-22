"""Package 77 B: the controls that need a prepared character or a window opened in its own way (the story p77_story*, p77_own and the
robot p77_rest do the others): the menus of a status, of a doll slot, of a cell, of the tray; the windows of the effects, of the sources, of
a counter, of the class magic; the prices paid with attention; the questions with a "No". Every use is measured like everywhere.
Run: python Wp_claude/tests/walkthrough/p77_more.py [part ...] [--json FILE]"""
import json
import os
import sys
import traceback
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import p77_rest as pr  # noqa: E402
import ui_sweep  # noqa: E402
from p77_kit import KNOWN, Player, export, pump  # noqa: E402
from PySide6.QtWidgets import QMenu  # noqa: E402

PARTS = []


def part(fn):
    PARTS.append(fn)
    return fn


class More(pr.Walk):
    """The robot on one opener; only what nothing has used yet."""

    def __init__(self, seen=()):
        super().__init__()
        self.todo, self.seen_before = [], set(seen)
        self.only = lambda cid: cid not in self.seen_before and not set(Player.cover.get(cid, {}).get("effects", ())) - {"nothing"}

    def go(self, area, open_):
        self.done = {}
        self.todo = [(area, open_)]
        self.run(("window:", "tab:", "block:", "popup:", "lite:"))       # not the menus again for every window

    def menu_all(self, area, menu, texts=()):
        """Every entry of a menu, each on a fresh character. menu(p) opens it."""
        self.fresh()
        m = menu(self.p)
        n = len([a for a in m.actions() if a.text() and not a.isSeparator()])
        for i in range(n):
            self.fresh()
            m = menu(self.p)
            acts = [a for a in m.actions() if a.text() and not a.isSeparator()]
            if i >= len(acts):
                continue
            if acts[i].menu() is not None:
                subs = [a for a in acts[i].menu().actions() if a.text() and not a.isSeparator() and a.isEnabled()]
                for a in subs[:3]:
                    self.p.popup(acts[i].menu(), act=a, area=area)
                continue
            if acts[i].isEnabled():
                self.p.popup(m, act=acts[i], area=area)


def change(p, **fields):
    """A prepared character: shown again."""
    p.session.character = replace(p.session.character, **fields)
    p.win.character_changed()
    pump()


def then(prepare, open_):
    def fn(p):
        prepare(p)
        pump()
        return open_(p)
    return fn


def page(key):
    def fn(p):
        from wp.ui.page_window import open_page
        w = open_page(p.win, key)
        t = getattr(w.page, "table", None)
        if t is not None and t.rowCount():
            t.selectRow(0)
        pump()
        return w
    return fn


def tab(tid):
    return lambda p: pr.Walk.show_tab(p, tid)


@part
def combat(m):
    def start(p):
        p.session.dispatch("start_combat")
        change(p, trauma=0)
    m.go("block:combat", then(start, lambda p: p.win.blocks["combat"]))


@part
def statuses(m):
    def box(i):
        def menu(p):
            b = p.win.blocks["statuses"]
            return b.boxes[i].menu()
        return menu
    m.fresh()
    n = len(m.p.win.blocks["statuses"].boxes)
    for i in range(min(n, 3)):
        m.menu_all("statuses", box(i))
    m.menu_all("statuses", lambda p: p.win.blocks["statuses"].filter_menu())
    m.go("window:PageWindow:statuses", page("statuses"))

    def catalog(p):
        w = page("statuses")(p)
        w.page.source.setCurrentIndex(w.page.source.count() - 1)
        w.page.table.selectRow(0)
        pump()
        return w
    m.go("window:PageWindow:statuses", catalog)
    m.go("window:StatusAddDialog", pr.status_new)


@part
def doll(m):
    m.menu_all("doll", lambda p: tab("doll")(p).click("fingers"))

    def ready(p):
        d = tab("doll")(p)
        p.win.answer_text = pr.SAMPLE
        dlg = pr.opened(p, d.copy_ready)
        dlg.widgets["name"].setText(pr.SAMPLE) if "name" in dlg.widgets and hasattr(dlg.widgets["name"], "setText") else None
        dlg.save()
        pump()
        d = tab("doll")(p)
        return d.click_ready(next(i for i in d.ready_tiles if i != "unarmed"))
    m.menu_all("doll", ready)

    def other(p):
        items = tuple(replace(i, equipped=False) if i.iid == "scan_ring" else i for i in p.session.character.items)
        change(p, items=items)
        return tab("doll")(p).click("fingers")
    m.menu_all("doll", other)


@part
def quick(m):
    def menu(p):
        panel = p.win.blocks["quick_access"].panel
        panel.put(0, {"kind": "command", "id": "rest"})
        pump()
        panel.open_menu(0)
        return panel.menu
    m.menu_all("quick", menu)

    def size(p):
        panel = p.win.blocks["quick_access"].panel
        return pr.opened(p, panel.open_size)
    m.go("window:SizeDialog", size)


@part
def resources(m):
    def order(p):
        b = p.win.blocks["resources"]
        rows = [r for r in b.rows.values()]
        return b.row_menu(rows[1].rid) if hasattr(b, "row_menu") else None
    m.fresh()
    if order(m.p) is not None:
        m.menu_all("resources", order)
    from wp.ui import sources_dialog
    m.go("window:SourcesDialog", lambda p: pr.opened(p, lambda: sources_dialog.open_sources(p.win, "hp_max")))
    b = lambda p: p.win.blocks["resources"]                          # noqa: E731
    m.go("window:EditPopup", lambda p: pr.opened(p, lambda: b(p).open_editor("hp")))
    m.go("window:AmountDialog", lambda p: pr.opened(p, lambda: tab("abilities")(p).act("damage")))
    m.go("window:AmountDialog", lambda p: pr.opened(p, lambda: b(p).press("hp", "heal")))


@part
def items(m):
    def first(key, place, want=lambda i: True):
        def fn(p):
            pg = tab(place)(p)
            it = next(i for i in p.session.character.items if want(i) and pg.item_of(i.iid) is not None)
            return pr.opened(p, lambda: pg.item_act(key, pg.item_of(it.iid)))
        return fn
    m.go("window:ItemCard", first("card", "inventory"))
    m.go("window:CounterDialog", first("set_charges", "inventory", lambda i: i.iid == "scan_wand"))
    m.go("window:DurabilityDialog", first("durability", "inventory", lambda i: i.durability))
    for tid, iid in (("inventory", "scan_wand"), ("inventory", "scan_axe"), ("pouch", "scan_arrows"), ("base", "scan_lamp")):
        def pick(p, tid=tid, iid=iid):
            pg = tab(tid)(p)
            row = next((r for r, x in enumerate(pg.rows) if iid in str(x)), 0)
            pg.table.selectRow(row)
            pump()
            return pg
        m.go("tab:" + tid, pick)

    def quick_item(p):
        pg = tab("inventory")(p)
        return pr.opened(p, lambda: pg.act("new_item"))
    m.go("window:QuickItemDialog", quick_item)


@part
def class_windows(m):
    m.go("window:ClassMagicDialog", lambda p: pr.opened(p, lambda: tab("class")(p).act("class_magic")))
    m.go("window:OwnAbilityDialog", lambda p: pr.opened(p, lambda: tab("class")(p).act("add_own")))


@part
def effects(m):
    from wp.ui.effect_dialog import open_effects

    def feat(p):
        return pr.opened(p, lambda: open_effects(p.win, None, "feats", p.session.character.feats[0].fid))

    def status(p):
        sid = p.session.character.statuses[0].sid
        return pr.opened(p, lambda: open_effects(p.win, None, "statuses", sid))
    m.go("window:EffectDialog", status)
    m.go("window:EffectDialog", feat)


@part
def forms(m):
    ch = lambda p: p.session.character                              # noqa: E731
    first = {"feats": lambda c: c.feats[0].fid, "items": lambda c: "scan_axe", "skills": lambda c: c.skills[0].name,
             "pools": lambda c: c.pools[-1].pid, "spells": lambda c: c.spells[0].spid
             if hasattr(c.spells[0], "spid") else c.spells[0].sid, "statuses": lambda c: c.statuses[0].sid,
             "injuries": lambda c: c.injuries[0].iid if hasattr(c.injuries[0], "iid") else c.injuries[0].jid,
             "quirks": lambda c: c.quirks[0].kid, "drives": lambda c: c.drives[0].did,
             "attacks": lambda c: c.attacks[0].rid, "maneuvers": lambda c: c.maneuvers[0].mid}
    for form in ("feats", "feats_natural", "items", "items_natural", "items_own", "items_base", "items_unarmed", "skills", "pools",
                 "spells", "spells_own", "statuses", "statuses_own", "statuses_natural", "injuries", "quirks", "drives", "attacks", "maneuvers"):
        base = form.split("_")[0]
        try:
            oid = first[base](ch(m.p)) if base in first else ""
        except (IndexError, AttributeError) as e:
            print("NO ROW", form, repr(e))
            continue
        m.go("window:FormDialog:" + form, pr.form(form, oid))
        m.fresh()
        dlg = pr.opened(m.p, lambda: pr.form(form, oid)(m.p))
        if dlg is not None:
            m.p.step = "form " + form
            m.p.click(dlg.save_button)


@part
def training(m):
    def rich(p):
        change(p, attention=9, training=9000, trauma=9)
    for tid in ("training",):
        m.go("tab:" + tid, then(rich, tab(tid)))
    for pid in ("attention_to_base_points", "attention_to_training", "buy_maneuver", "buy_professionalism", "buy_spell_upgrade",
                "convert_attention", "raise_heal_rating", "remove_ot_attention", "catalog:tr_base_point"):
        def ready(p, pid=pid):
            rich(p)
            dlg = pr.purchase(pid)(p)
            for key, w in getattr(dlg, "widgets", {}).items():
                if hasattr(w, "setText") and hasattr(w, "text") and not w.text():
                    w.setText(pr.SAMPLE)
            if hasattr(dlg, "changed"):
                dlg.changed()
            pump()
            return dlg
        m.go("window:PurchaseDialog:purchase:" + pid, ready)


@part
def windows(m):
    m.go("window:PageWindow:injuries", page("injuries"))

    def tired(p):
        ch = p.session.character
        change(p, hp_current=1, in_combat=False) if hasattr(ch, "in_combat") else change(p, hp_current=1)
        p.session.dispatch("end_combat")
    m.go("window:PageWindow:rest", then(tired, page("rest")))
    m.go("window:ShortRestDialog", then(tired, lambda p: pr.opened(p, lambda: page("rest")(p).page.act("short_rest"))))

    def spells(p):
        w = page("catalogs")(p)
        w.page.set_kind("spells") if hasattr(w.page, "set_kind") else None
        w.page.table.selectRow(0)
        pump()
        return w
    m.go("window:PageWindow:catalogs", spells)


@part
def boxes(m):
    """The questions with named answers: the drop below 0 HP, the unsaved changes; the plain "No"."""
    p = m.p
    for key in ("save", "discard", "cancel"):
        m.fresh()
        p = m.p
        p.win.set_setting("autosave", False)
        p.session.dispatch("adjust_value", resource="hp", delta=1)
        p.win.answer_choice = key
        name = p.session.name
        p.win.answer_path = p.pick_file()
        p.menu("open")
        p.check("unsaved, '%s'" % key, name, p.session.name)
        p.win.set_setting("autosave", True)
    for key in ("resting", "dying"):
        m.fresh()
        p = m.p
        p.win.answer_choice = key
        p.session.dispatch("set_value", resource="hp", value=4)
        p.session.dispatch("set_value", resource="hp", value=-2)
        pump()
    m.fresh()
    m.p.win.actions["exit"].isEnabled()


@part
def tray(m):
    from wp.ui import lite_mode
    m.fresh()
    mode = lite_mode.of(m.p.win)
    menu = mode.tray_menu() if hasattr(mode, "tray_menu") else getattr(getattr(mode, "tray", None), "menu", None)
    print("tray", menu)
    if isinstance(menu, QMenu):
        for a in [a for a in menu.actions() if a.text() and not a.isSeparator() and "xit" not in a.objectName()]:
            print("tray entry", a.text(), a.isEnabled())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    target = ""
    if "--json" in sys.argv:
        target = sys.argv[sys.argv.index("--json") + 1]
        args.remove(target)
    seen = set()
    if "--seen" in sys.argv:                          # what the other parts used already (their files)
        folder = sys.argv[sys.argv.index("--seen") + 1]
        args.remove(folder)
        for f in os.listdir(folder):
            if f.endswith(".json"):
                with open(os.path.join(folder, f), encoding="utf-8") as h:
                    seen |= {c for c, rec in json.load(h)["cover"].items() if set(rec["effects"]) - {"nothing"}}
    m = More(seen)
    for fn in PARTS:
        if args and fn.__name__ not in args:
            continue
        m.p.step = "more " + fn.__name__
        try:
            fn(m)
        except Exception:  # noqa: BLE001
            print("BROKEN PART", fn.__name__, traceback.format_exc()[-900:], flush=True)
    for cid, rec in sorted(Player.cover.items()):
        print("%s | %s" % (cid, "; ".join(x[:110] for x in rec["effects"][:2])))
    for cid, why in sorted(m.grey.items()):
        if cid not in Player.cover:
            print("GREY %s | %s" % (cid, why))
    for e in Player.errors:
        print("ERROR", e)
    print("used %d, of the inventory %d of %d, errors %d" % (len(Player.cover), len(set(Player.cover) & set(KNOWN)), len(KNOWN), len(Player.errors)))
    if target:
        export(target)


if __name__ == "__main__":
    main()
