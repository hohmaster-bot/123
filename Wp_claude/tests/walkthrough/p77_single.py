"""Package 77 B: the controls that need a state of their own: every entry of the menu of a status, a spell cast in armor, a class magic
typed by hand, the picture behind the window, the reset of the keys ... The other parts: p77_last and the scripts it names.
Run: python Wp_claude/tests/walkthrough/p77_single.py [part ...] [--seen FOLDER] [--json FILE]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import p77_more as pm  # noqa: E402
import p77_rest as pr  # noqa: E402
from p77_kit import pump  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402
from p77_last import MARK, edit, save, type_into  # noqa: E402,F401
from p77_more import change, page, tab, then  # noqa: E402,F401

pm.PARTS.clear()
part = pm.part


@part
def singles(m):
    """One control, one state."""
    from wp.core.effects import Effect
    from wp.model.character import Feat, Spell
    from wp.ui import dialogs, lite_mode, run_action
    import ui_scan

    def fresh(step):
        m.fresh()
        m.p.step = step
        return m.p

    def press(p, root, area, cid, index=0):
        """The control by its id."""
        got = m.widgets(pr.Walk.seen(root), area).get(cid, [])
        if not got:
            return print("NOT THERE", cid)
        w = got[min(index, len(got) - 1)]
        return pr.use(p, w)

    # the narrow window: the attacks are folded into one button
    p = fresh("1024: the attacks behind a button")
    p.session.dispatch("start_combat")
    p.win.resize(1024, 768)
    pump()
    press(p, p.win.blocks["combat"], "block:combat", "block:combat/CombatBlock.buttons.attacks")
    for key in ("theme.light", "theme_follow_system"):
        p = fresh("the menu " + key)
        if key in p.win.actions:
            p.menu(key)
        else:
            print("NO MENU", key, [k for k in p.win.actions if "theme" in k])
    p = fresh("the menu of the tray")
    mode = lite_mode.of(p.win)
    tray = lite_mode.LiteMode(p.win).tray if not hasattr(mode, "tray") or mode.tray is None else mode.tray
    tray.show_state()
    for key in ("editor", "settings", "pages", "lite", "full"):
        a = tray.acts[key]
        label = ui_scan.clean(a.text())
        p.use("menu:tray/%s" % (label if label in ui_scan.known_texts() else "*"), a.trigger)
    # the row menus
    p = fresh("the quick panel: a cell is moved")
    panel = p.win.blocks["quick_access"].panel
    panel.put(0, {"kind": "command", "id": "rest"})
    pump()
    panel.open_menu(0)
    print("quick menu", [(a.text(), a.menu() is not None) for a in panel.menu.actions()])
    # a status: every entry of its menu, switched off and in the favourites
    for key in ("switch", "star", "open", "hide", "effects", "form", "picture", "remove", "delete"):
        for star in ((False, True) if key == "star" else (False,)):
            p = fresh("statuses: " + key)
            edit(p)
            b = p.win.blocks["statuses"]
            off = next(st.sid for st in p.session.character.statuses if not st.active)
            b.favorite(off, star) if star else None
            b.set_mode(list(b.filters)[0])
            b.toggle_off() if hasattr(b, "toggle_off") else None
            pump()
            box = next((x for x in b.boxes if x.it.what == "status"), None)
            if box is None:
                p.session.dispatch("activate_status", sid=off, ticks=3)
                pump()
                box = next((x for x in b.boxes if x.it.what == "status"), None)
            if box is None:
                print("NO STATUS BOX", [(x.it.key, x.it.what) for x in b.boxes][:5])
                break
            menu = box.menu()
            p.win.answer_path = os.path.join(p.tmp, "none.png")
            p.popup(menu, act=menu.acts[key], area="statuses")
    p = fresh("statuses: the filter, all")
    b = p.win.blocks["statuses"]
    b.set_mode(list(b.filters)[-1])
    pump()
    fm = b.filter_menu()
    p.popup(fm, act=fm.actions()[0], area="statuses")
    # the questions of the program
    p = fresh("a spell in armor: the failure roll")
    ch = p.session.character
    change(p, items=tuple(pm.replace(i, spell_failure_pct=20) for i in ch.items), balance_current=9)
    pg = tab("spells")(p)
    pg.table.selectRow(next(i for i, x in enumerate(pg.rows) if x[1] == 1))
    p.win.answer = True
    p.click(pg.buttons["cast"], force=True)
    p = fresh("an item that is switched on for a day or a decade")
    change(p, items=tuple(pm.replace(i, activation_day=1, activation_decade=5) if i.iid == "scan_ring" else i for i in ch.items))
    pg = tab("inventory")(p)
    p.use("tab:inventory/InventoryPage.buttons.activate", lambda: pg.item_act("activate", pg.item_of("scan_ring")))
    p = fresh("the quest of a drive in its cell")
    pg = tab("drives")(p)
    p.use("tab:drives/DrivesPage.table", lambda: pg.cell_clicked(0, pg.COLS.index("quest")))
    p = fresh("the name of the race")
    edit(p)
    pg = tab("race")(p)
    p.type(pg.name, MARK)
    p.click(pg.buttons["set_name"], force=True)
    # a spell of the catalog on the tab of the spells
    for key in ("add", "buy", "to_self", "copy"):
        p = fresh("a spell that is not known: " + key)
        edit(p)
        p.win.answer_int = 2
        pg = tab("spells")(p)
        pg.mode.setCurrentIndex(pg.mode.count() - 1)
        pg.search.setText("haste")
        pump()
        pg.table.selectRow(next(i for i, x in enumerate(pg.rows) if x[0]))
        pump()
        if key in pg.buttons and pg.buttons[key].isVisibleTo(p.win):
            p.click(pg.buttons[key], force=True)
        else:
            print("HIDDEN", key, pg.rows[:2])
    p = fresh("a family of skills asks its name")
    edit(p)
    w = page("catalogs")(p)
    row = next(((k, r[0]) for k in ("skills",) for r in __import__("wp.catalog.catalog_index", fromlist=["x"]).rows(p.session.catalog(k))
                if __import__("wp.app.ui_data", fromlist=["x"]).needs_sub(p.session, k, r[0])), None)
    for i in range(w.page.types.count()):
        w.page.types.setCurrentIndex(i)
        if w.page.kind.currentData() == "skills":
            break
    pump()
    at = next((i for i, r in enumerate(w.page.rows) if r is not None and getattr(r, "id", "") == (row or ("", ""))[1]), None)
    if at is not None:
        w.page.table.selectRow(at)
        pump()
        p.click(w.page.buttons["add"], force=True)
        w.page.table.selectRow(at)
        pump()
        more = w.page.buttons["new_file"]
        if not more.isEnabled():
            print("new_file is grey")
        elif hasattr(more, "trigger") and not hasattr(more, "window"):      # package 79b: a line of the menu "More"
            pr.opened(p, more.trigger)
        else:
            p.click(more, force=True)
    # the magic of a class typed by the player
    p = fresh("the class magic")
    pg = tab("class")(p)
    dlg = pr.opened(p, lambda: pg.act("class_magic"))
    if dlg is not None:
        names = [k for k, v in vars(dlg).items() if hasattr(v, "count") and hasattr(v, "setCurrentIndex")]
        for k in names:
            w = getattr(dlg, k)
            p.choose(w, index=w.count() - 1)
        for cid, ws in m.widgets(dlg, "window:ClassMagicDialog").items():
            x = ws[-1]
            if x.isEnabled() and "button[" not in cid:
                pr.use(p, x)
    # the "no" of the windows that open from a page
    for name, open_ in (("CircleDialog", pr.circle), ("ShortRestDialog", lambda p: pr.opened(p, lambda: tab_rest(p))),
                        ("CounterDialog", lambda p: pr.opened(p, lambda: p.win.blocks["bottom_strip"].new_counter())
                         if hasattr(p.win.blocks["bottom_strip"], "new_counter") else None)):
        p = fresh("no: " + name)
        try:
            d = open_(p)
        except Exception as e:  # noqa: BLE001
            print("NO WINDOW", name, repr(e))
            continue
        no = [(c, ws) for c, ws in m.widgets(pr.Walk.seen(d), "window:" + name).items() if "\u041e\u0442\u043c\u0435\u043d\u0430" in c] if d is not None else []
        if no:
            p.click(no[0][1][0], force=True)
        else:
            print("NO CANCEL", name)
    # the pain given back for the comfort, the OT typed by hand
    p = fresh("OT by hand")
    w = page("injuries")(p)
    p.type(w.page.ot_edit, "3")
    p.click(w.page.ot_button, force=True)
    # an effect of a thing is changed and removed
    for key in ("change", "remove"):
        p = fresh("an effect: " + key)
        edit(p)
        from wp.ui.effect_dialog import open_effects
        fid = next(f.fid for f in p.session.character.feats if f.effects)
        d = pr.Walk.seen(open_effects(p.win, None, "feats", fid))
        d.list.setCurrentRow(0)
        pump()
        if key == "change":
            for k in ("value", "number", "formula"):
                if hasattr(getattr(d, k, None), "setText"):
                    getattr(d, k).setText("5")
        p.click(d.buttons[key], force=True)


def tab_rest(p):
    change(p, hp_current=1, bp_current=5, trauma=5)
    return page("rest")(p).page.act("short")


def rows_of(tid, prefer=None):
    """A tab with the row whose first cell is the wanted id (else the first row)."""
    def fn(p):
        edit(p)
        pg = tab(tid)(p)
        pg.table.selectRow(next((i for i, x in enumerate(pg.rows) if x and x[0] == prefer), 0))
        pump()
        return pg
    return fn


def proved(p, w, ok, text):
    """An effect the comparing of the screens does not see (a selection, an order, a field of a hidden page), checked here by hand."""
    cid = w if isinstance(w, str) else p.cid(w)
    print("PROVED" if ok else "NOT PROVED", cid, text)
    if ok:
        p.note(cid, "checked: " + text)


@part
def few(m):
    """One control at a time; a step that cannot be done says why and the others go on."""
    from wp.ui import item_dialogs as idl

    def step(name, fn):
        m.fresh()
        m.p.step = name
        try:
            why = fn(m.p)
            if isinstance(why, str):
                print("WHY", name, "|", why)
        except Exception as e:  # noqa: BLE001
            print("CANNOT", name, "|", repr(e)[:200])

    def link(p):
        pg = rows_of("feats")(p)
        pg.holder.setCurrentIndex(pg.holder.count() - 1)
        p.click(pg.buttons["link"], force=True)
    step("an ability linked to its holder", link)

    def level_item(p):
        ch = p.session.character
        from wp.model.class_types import QualificationAbility as Qa
        change(p, training=9000, items=tuple(pm.replace(i, qualification_abilities=(Qa("q1", "one", level=1), Qa("q2", "two", level=2)))
                                             if i.iid == "scan_axe" else i for i in ch.items))
        edit(p)
        return ch

    def training(p):
        level_item(p)
        pg = tab("training")(p)
        if not pg.table.rowCount():
            return "no item with levels"
        p.use("tab:training/TrainingPage.table", lambda: pg.table.selectRow(0))
        proved(p, pg.table, pg.selected() is not None, "a row is taken")
        p.click(pg.buttons["qualify"], force=True)
        if "remove_taken" in pg.buttons:
            pg.catalog.selectRow(0)
            print("remove_taken", pg.buttons["remove_taken"].isVisible(), pg.buttons["remove_taken"].isEnabled())
            p.click(pg.buttons["remove_taken"], force=True)
    step("the levels of an item", training)

    def qualify(p):
        level_item(p)
        pg = tab("inventory")(p)
        pg.item_act("select", pg.item_of("scan_axe")) if False else None
        pg.table.selectRow(next((i for i, x in enumerate(pg.rows) if x and x[0] == "scan_axe"), 0)) if hasattr(pg, "table") and hasattr(pg, "rows") else None
        p.use("tab:inventory/InventoryPage.buttons.qualify", lambda: pg.item_act("qualify", pg.item_of("scan_axe")))
    step("the levels of an item from the inventory", qualify)

    def base(key):
        def fn(p):
            ch = p.session.character
            change(p, items=tuple(pm.replace(i, activation_day=1) if i.iid == "scan_ring" else i for i in ch.items))
            r = p.session.dispatch("move_item", iid="scan_ring", to="base") if key == "?" else None
            edit(p)
            inv = tab("inventory")(p)
            for iid in ("scan_ring", "scan_axe"):
                r = inv.item_act("to_base", inv.item_of(iid))
                pump()
            pg = rows_of("base", "scan_ring" if key == "activate" else "scan_axe")(p)
            print("base", [x[0] for x in pg.rows if x], r)
            p.click(pg.buttons[key], force=True)
        return fn
    step("activate on the base", base("activate"))
    step("durability on the base", base("durability"))

    def card(key):
        def fn(p):
            edit(p)
            pg = tab("inventory")(p)
            if key == "no_picture":
                img = os.path.join(p.tmp, "i.png")
                from PySide6.QtGui import QImage
                QImage(16, 16, QImage.Format_RGB32).save(img)
                p.win.answer_path = img
                pr.Walk.seen(pg.open_card(pg.item_of("scan_axe"))).press("picture")
                pump()
            for it in p.session.character.items if key == "to_base" else (pg.item_of("scan_axe"),):
                d = pr.Walk.seen(pg.open_card(it, extra=() if key == "to_base" else (key,)))
                if key in d.buttons:
                    break
            if key not in d.buttons:
                return "no such button: %s" % sorted(d.buttons)
            p.click(d.buttons[key], force=True)
        return fn
    step("the card: no picture", card("no_picture"))
    step("the card: to the base", card("to_base"))

    def notes(where):
        def fn(p):
            from wp.ui import dialogs, layout_editor  # noqa: F401
            edit(p)
            tr = p.win.tr
            p.menu("notes")
            d = pr.Walk.seen(p.win.notes_dialog)
            panel = d.notes
            panel.text.setText("one")
            panel.act("add")
            panel.select(panel.items[-1]["id"])
            p.type(panel.text, "two")
            p.click(panel.buttons["save"], force=True)
            panel.select(panel.items[-1]["id"])
            panel.place.setCurrentIndex(panel.place.count() - 1)
            p.click(panel.buttons["move"], force=True)
            print("notes", panel.items)
            return None if d or tr else "?"
        return fn
    step("a note of the owner", notes("NotesDialog"))

    def magic(p):
        pg = tab("class")(p)
        d = pr.opened(p, lambda: pg.act("class_magic"))
        d.progression.setCurrentIndex(d.progression.count() - 1)
        d.mana_mode.setCurrentIndex(d.mana_mode.findData(d.magic["manual_mode"]))
        pump()
        p.use("window:ClassMagicDialog/ClassMagicDialog.levels.*", lambda: d.levels[0].setValue(d.levels[0].value() + 1))
        proved(p, "window:ClassMagicDialog/ClassMagicDialog.levels.*", d.params()["circle_table"][0] == d.levels[0].value(), "the table that is saved has it")
        p.type(d.mana, "7")
    step("the magic of the class by hand", magic)

    def status(key):
        def fn(p):
            ch = p.session.character
            off = next((x.sid for x in ch.statuses if not x.active), None)
            w = page("statuses")(p)
            pg = w.page
            for i in range(pg.source.count()):
                pg.source.setCurrentIndex(i)
                pump()
                for r in range(pg.table.rowCount()):
                    pg.table.selectRow(r)
                    pump()
                    if pg.buttons[key].isEnabled():
                        p.win.answer_int = 2
                        p.click(pg.buttons[key], force=True)
                        return None
            return "never enabled; off: %s" % off
        return fn
    step("the window of statuses: on", status("on"))
    step("the window of statuses: on self", status("self"))

    def lite_pages(p):
        from wp.ui import lite_mode
        edit(p)
        mode = lite_mode.of(p.win)
        mode.enter()
        d = mode.editor_pages()
        d.press("add") if hasattr(d, "press") else d.act("add")
        pump()
        from wp.app import lite_data
        was = [x["id"] for x in lite_data.pages(p.session)]
        p.click(d.buttons["left"], force=True)
        now = [x["id"] for x in lite_data.pages(p.session)]
        proved(p, d.buttons["left"], was != now and was[-1] == now[-2], "the page went one place to the left: %s -> %s" % (was, now))
        d.pick_panel(0)
        p.win.session_settings("lite_place", plate=d.place_id(), rect=(5, 5, 200, 100))
        d.refresh(p.session)
        pump()
        p.click(d.buttons["place_reset"], force=True)
    step("the pages of Lite", lite_pages)

    def quick(p):
        d = pr.Walk.seen(pr.chooser(p))
        if "command" not in d.kinds:
            return "kinds %s" % sorted(d.kinds)
        p.click(d.kinds["command"], force=True)
        proved(p, d.kinds["command"], d.kind == "command" and d.list.count() > 3, "%d commands to choose from" % d.list.count())
    step("a command in a quick cell", quick)

    def rest(p):
        change(p, bp_current=5)
        print("mana", p.session.dispatch("set_value", resource="mana", value=0), p.session.character.mana)
        tab_rest(p)
        d = next((x for x in QApplication.allWidgets() if type(x).__name__ == "ShortRestDialog"), None)
        if d is None or d.mana is None:
            return "no mana row"
        p.type(d.mana, "1")
    step("mana on a short rest", rest)

    def add(p):
        d = pr.Walk.seen(pr.status_new(p))
        print("add", type(d).__name__, d.isVisible())
        p.type(d.name, "Own 77")
        p.type(d.text, "the text of it")
        d.ok.click()
        pump()
        st = [x for x in p.session.character.statuses if "Own 77" in x.name]
        proved(p, d.text, bool(st) and st[0].note == "the text of it", "the status has the text %r" % ([x.note for x in st],))
        d = pr.Walk.seen(pr.status_new(p))
        d.show_page("basic")
        pump()
        p.click(d.make, force=True)
        proved(p, d.make, d.page == "new", "the page of a new status is open")
    step("a status of one's own with a text", add)

    def tables(form, oid):
        def fn(p):
            edit(p)
            from wp.ui.form_dialog import open_form
            d = pr.Walk.seen(open_form(p.win, form, oid(p) if callable(oid) else oid))
            for w in d.widgets.values():
                if hasattr(w, "remove_row") and w.isVisible():
                    if w.add_button.isEnabled():
                        w.add_row()
                    p.use(p.cid(w.table), lambda: w.table.selectRow(0))
                    for c in range(w.table.columnCount()):
                        x = w.table.cellWidget(0, c)
                        if x is not None and x.count() > 1:
                            p.choose(x, index=(x.currentIndex() + 1) % x.count())
                    w.table.setCurrentCell(0, 0)
                    p.click(w.remove_button, force=True)
        return fn
    c = m.p.session.character
    step("tables of an item", tables("items", c.items[0].iid))
    step("tables of an item: the fist", tables("items_unarmed", c.items[0].iid))
    step("tables of a pool", tables("pools", c.pools[0].pid))
    step("tables of an ability", tables("feats_natural", c.feats[0].fid))

    def purchase(kind):
        def fn(p):
            change(p, training=9000)
            from wp.ui.purchase_dialog import open_purchase
            d = pr.Walk.seen(open_purchase(p.win, kind))
            if d is None:
                return "no window"
            for w in d.widgets.values():
                if hasattr(w, "remove_row"):
                    w.add_row()
                    p.use(p.cid(w.table), lambda: w.table.selectRow(0))
                    w.table.setCurrentCell(0, 0)
                    p.click(w.remove_button, force=True)
                elif hasattr(w, "count"):
                    p.choose(w, index=w.count() - 1)
                    proved(p, w, w.count() > 0 and w.currentIndex() == w.count() - 1, "%d to choose from" % w.count())
                elif hasattr(w, "setText"):
                    p.type(w, "2")
        return fn
    step("professionalism", purchase("buy_professionalism"))
    step("the rating of healing", purchase("raise_heal_rating"))

    def lite_heads(p):
        from wp.ui import lite_mode
        mode = lite_mode.of(p.win)
        mode.enter()
        pump()
        for cid, ws in m.widgets(mode.lite, "lite:window").items():
            if any(k in cid for k in (".combat", ".zero", ".more", "ac:5", "comfort", "Pressure", "stance", "attacks", "heal")):
                x = [w for w in ws if w.isVisibleTo(mode.lite)]
                print("lite", cid, len(ws), len(x))
                if x:
                    pr.use(p, x[0])
    step("Lite", lite_heads)

    def own(p):
        pg = tab("class")(p)
        d = pr.opened(p, lambda: pg.act("add_own"))
        if not hasattr(d, "text"):
            return "keys %s" % sorted(pg.buttons)
        p.type(d.text, "the text")
        proved(p, d.text, d.text.toPlainText() == "the text", "the text is kept until OK (its effect: p77_own)")
    step("an own ability of the class", own)
    assert idl


if __name__ == "__main__":
    pm.main()
