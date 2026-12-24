"""Package 77 B: the last controls of UI/inventory.json, each with the state it needs (another kind of the narrative, a spell that is not
known, a page of Lite with the plates of package 75, a second look, a note ...). The other parts: p77_story*, p77_own, p77_rules, p77_rest,
p77_more. Run: python Wp_claude/tests/walkthrough/p77_last.py [part ...] [--seen FOLDER] [--json FILE]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import p77_more as pm  # noqa: E402
import p77_rest as pr  # noqa: E402
from p77_kit import pump  # noqa: E402
from p77_more import change, page, tab, then  # noqa: E402
from PySide6.QtWidgets import QComboBox, QDialog, QLineEdit, QPlainTextEdit  # noqa: E402

pm.PARTS.clear()
part = pm.part
MARK = "77"


def edit(p, on=True):
    p.session.set_editor_mode(on)
    pump()


def type_into(p, dlg):
    """One text of the form is changed, so a save has something to save."""
    for key, w in dlg.widgets.items():
        if key in ("name", "title", "text", "note", "penalty") and isinstance(w, (QLineEdit, QPlainTextEdit)) and w.isEnabled():
            p.type(w, (w.text() if isinstance(w, QLineEdit) else w.toPlainText()) + MARK)
            return key
    for key, w in dlg.widgets.items():                       # no text of its own: a number or a choice
        if isinstance(w, QLineEdit) and w.isEnabled():
            p.type(w, "3" if w.text() != "3" else "4")
            return key
        if isinstance(w, QComboBox) and w.count() > 1 and w.isEnabled():
            p.choose(w, index=(w.currentIndex() + 1) % w.count())
            return key
    for key, w in dlg.widgets.items():                       # only tables: a row with its first cell
        if hasattr(w, "add_row") and w.add_button.isEnabled():
            p.click(w.add_button, force=True)
            for c in range(w.table.columnCount()):
                if w.table.cellWidget(0, c) is None and w.table.item(0, c) is not None and not w.table.item(0, c).text():
                    w.table.item(0, c).setText(MARK)
                    break
            return key
    return None


def save(p, dlg):
    if dlg is None:
        print("NO FORM", p.step)
        return
    pr.Walk.seen(dlg)
    type_into(p, dlg)
    p.click(dlg.save_button, force=True)
    if dlg.isVisible():
        print("NOT SAVED", p.step, dlg.message.text())


@part
def forms(m):
    from wp.model.character import Item
    ch = lambda: m.p.session.character                                            # noqa: E731
    ids = {"feats": lambda: ch().feats[0].fid, "items": lambda: "scan_axe", "skills": lambda: ch().skills[0].name,
           "pools": lambda: ch().pools[-1].pid, "statuses": lambda: ch().statuses[0].sid, "spells": lambda: ch().spells[1].spid,
           "injuries": lambda: ch().injuries[0].iid}
    for form in ("feats", "feats_natural", "items", "items_natural", "items_own", "skills", "pools", "statuses", "statuses_own",
                 "statuses_natural", "spells_own"):
        m.fresh()
        edit(m.p)
        m.p.step = "form " + form
        save(m.p, pr.form(form, ids[form.split("_")[0]]())(m.p))
    for form in ("feats", "items", "items_unarmed", "pools", "feats_natural"):          # a row of a table comes and goes
        for w in ("remove_button", "table", "list"):
            m.fresh()
            edit(m.p)
            m.p.step = "table " + form
            if form == "items_unarmed":       # the form of the own copy of the bare fist: made from the doll
                dlg = pr.Walk.seen(pr.opened(m.p, lambda: pr.Walk.show_tab(m.p, "doll").copy_ready()))
            else:
                dlg = pr.Walk.seen(pr.form(form, ids.get(form.split("_")[0], lambda: "")())(m.p))
            fields = [x for x in dlg.widgets.values() if hasattr(x, "add_row")]
            for t in fields[:6]:
                if t.isEnabled() and t.add_button.isEnabled():
                    m.p.click(t.add_button, force=True)
                    if t.table.rowCount():
                        t.table.setCurrentCell(0, 0)
                    if w == "remove_button":
                        m.p.click(t.remove_button, force=True)
                    elif w == "table":
                        m.p.row(t.table, 0)
                        plain = [c for c in range(t.table.columnCount()) if t.table.cellWidget(0, c) is None and t.table.item(0, c)]
                        if plain:
                            m.p.use(m.p.cid(t.table), lambda t=t, c=plain[0]: t.table.item(0, c).setText(MARK))
    del Item


@part
def records(m):
    """The window of the pools, attacks, maneuvers: an attack and a maneuver of the player, their forms."""
    from wp.ui.records_dialog import open_records
    for kind, name in (("attacks", ""), ("maneuvers", MARK)):
        m.fresh()
        p = m.p
        edit(p)
        p.step = "records " + kind
        d = pr.Walk.seen(pr.opened(p, lambda: open_records(p.win)))
        p.win.answer_text = name or MARK
        p.choose(d.kind, value=kind)
        for key in ("new", "add"):
            if key in d.buttons:
                p.click(d.buttons[key], force=True)
        if p.win.form_dialog is not None and p.win.form_dialog.form == kind:
            save(p, p.win.form_dialog)
        d.reload()
        d.list.setCurrentRow(d.list.count() - 1)
        pump()
        p.win.form_dialog = None
        p.click(d.buttons["edit"], force=True)
        save(p, p.win.form_dialog)


@part
def narrative(m):
    for kind in ("quest", "court", "story", "lens", "quirk"):
        def ready(p, kind=kind):
            edit(p)
            pg = tab("narrative")(p)
            pg.kind.setCurrentIndex(pg.kind.findData(kind))
            pg.name_edit.setText(MARK + kind)
            pump()
            pg.act("add")
            pg = p.win.blocks["tabs"].pages["narrative"]
            if pg.table.rowCount():
                pg.table.selectRow(pg.table.rowCount() - 1)
            pump()
            return pg
        m.go("tab:narrative", ready)
        m.fresh()
        ready(m.p)
        m.p.step = "form of a " + kind
        m.p.win.form_dialog = None
        ready(m.p).act("edit_record" if kind == "quirk" else "card")
        save(m.p, m.p.win.form_dialog)
    m.go("tab:drives", lambda p: (edit(p), tab("drives")(p))[1])
    m.fresh()
    m.p.step = "the quest of a drive"
    pg = tab("drives")(m.p)
    m.p.win.form_dialog = None
    m.p.click(pg.buttons["quest"], force=True)
    save(m.p, m.p.win.form_dialog)
    m.go("window:FormDialog:drives_quest", lambda p: (tab("drives")(p).act("quest"), p.win.form_dialog)[1])


@part
def pages(m):
    def row_of(tid, want):
        def fn(p):
            edit(p)
            pg = tab(tid)(p)
            r = next((i for i, x in enumerate(pg.rows) if want(p, x)), 0)
            pg.table.selectRow(r)
            pump()
            return pg
        return fn
    item = lambda p, iid: next(i for i in p.session.character.items if i.iid == iid)        # noqa: E731
    m.go("tab:feats", row_of("feats", lambda p, x: True))
    m.go("tab:race", row_of("race", lambda p, x: True))
    m.go("tab:pouch", row_of("pouch", lambda p, x: True))
    m.go("tab:base", row_of("base", lambda p, x: True))

    def base_ring(p):
        change(p, items=tuple(pm.replace(i, stored=True, equipped=False) if i.iid in ("scan_ring", "scan_axe") else i for i in p.session.character.items))
        return row_of("base", lambda p, x: x[0] in ("scan_axe",))(p)
    m.go("tab:base", base_ring) if hasattr(pr.Robot, "character") and "stored" in type(item(m.p, "scan_axe")).__dataclass_fields__ else None

    def unknown(p):
        edit(p)
        pg = tab("spells")(p)
        pg.whose.setCurrentIndex(pg.whose.count() - 1) if hasattr(pg, "whose") else None
        pump()
        r = next((i for i, x in enumerate(pg.rows) if x[0] and not any(s.spid == x[0] for s in p.session.character.spells)), 0)
        pg.table.selectRow(r)
        pump()
        return pg
    m.go("tab:spells", unknown)
    m.go("tab:journal", tab("journal"))

    def bought(p):
        edit(p)
        change(p, training=9000)
        pg = tab("training")(p)
        for i in range(6):
            pg.catalog.selectRow(i)
            pump()
            if pg.buy_button.isEnabled() and pg.buy(1) is not None and pg.table.rowCount():
                break
        if pg.table.rowCount():
            pg.table.selectRow(0)
        pump()
        return pg
    m.go("tab:training", bought)

    def own_class(p):
        from wp.ui import dialogs
        p.session.dispatch("clear_class") if "clear_class" in dir(p.session) else None
        return pr.opened(p, lambda: dialogs.open_class_magic(p.win)) if hasattr(dialogs, "open_class_magic") else None
    own_class(m.p) if False else None


@part
def tabs(m):
    """The tabs of the row itself, on a wide window."""
    m.fresh()
    p = m.p
    p.win.resize(2560, 1400)
    pump()
    bar = p.win.blocks["tabs"].bar
    m.go("block:tabs", then(lambda p: p.win.resize(2560, 1400), lambda p: p.win.blocks["tabs"].bar.parentWidget()))
    print("tabs", type(bar).__name__, [n for n in dir(bar) if "tab" in n.lower() and not n.startswith("_")][:20])


@part
def lite(m):
    from wp.app import lite_data as ld

    def with_plates(kinds):
        def fn(p):
            from wp.ui import lite_mode
            edit(p)
            p.session.dispatch("start_combat")
            mode = lite_mode.of(p.win)
            mode.enter()
            mode.page("combat")
            pump()
            for k in kinds:
                p.win.session_settings("lite_panel_add", page="combat", kind=k)
            pump()
            return mode.lite
        return fn
    m.fresh()
    print("kinds", ld.KINDS)
    for k in ld.KINDS:
        m.go("lite:window", with_plates((k,)))

    def leave(p):
        p.session.dispatch("start_combat")
        return pr.lite("combat", False)(p)
    m.go("lite:window", leave)


@part
def windows(m):
    from wp.ui.design_dialog import open_designs
    from wp.ui.theme_editor import open_editor

    def designs(p):
        p.win.answer_text = MARK
        d = pr.opened(p, lambda: open_designs(p.win))
        d.press("copy")
        d.list.setCurrentRow(d.list.count() - 1)
        pump()
        return d
    m.go("window:DesignDialog", designs)

    def theme(p):
        d = pr.opened(p, lambda: open_editor(p.win))
        p.win.answer_text = MARK
        d.copy()
        pump()
        return d
    m.go("window:ThemeEditor", theme)

    def notes(p):
        from wp.ui.notes_dialog import open_notes
        d = pr.opened(p, lambda: open_notes(p.win))
        panel = d if hasattr(d, "place") else next(x for x in d.children() if hasattr(x, "place"))
        panel.text.setText(MARK)
        panel.act("add")
        panel.select(panel.items[-1]["id"])
        pump()
        return d
    m.go("window:NotesDialog", notes)

    def layout(p):
        p.menu("layout_editor")
        d = p.win.layout_editor if hasattr(p.win, "layout_editor") else next(
            t[0] for t in p.tops().values() if type(t[0]).__name__ == "LayoutEditor")
        panel = next(x for x in d.findChildren(object) if type(x).__name__ == "NotesPanel")
        panel.text.setText(MARK)
        panel.act("add")
        panel.select(panel.items[-1]["id"])
        pump()
        return d
    m.go("window:LayoutEditor", layout)

    def lite_page(p):
        from wp.ui import lite_mode
        edit(p)
        mode = lite_mode.of(p.win)
        mode.enter()
        d = mode.editor_pages()
        d.pick_panel(1)
        pump()
        return d
    m.go("window:PagesDialog", lite_page)

    def keys(p):
        w = page("settings")(p)
        w.page.show_section("keys") if hasattr(w.page, "show_section") else None
        from wp.settings import keys as ks
        p.win.session_settings("key_set", action=ks.PLAIN[0], key="F9")
        pump()
        return w
    m.go("window:PageWindow:settings", keys)

    def quirk(p):
        p.session.dispatch("adjust_value", resource="hp", delta=-1)
        w = page("injuries")(p)
        return w
    m.go("window:PageWindow:injuries", quirk)

    def drained(p):
        p.session.dispatch("edit_ability", ability="str", drain=2) if False else tab("abilities")(p)
        from wp.ui.tab_abilities import apply_hit
        apply_hit(p.win.blocks["tabs"].pages["abilities"], "str", 2, "drain")
        w = page("injuries")(p)
        w.page.drains.selectRow(0)
        pump()
        return w
    m.go("window:PageWindow:injuries", drained)
    m.go("tab:injuries", lambda p: (drained(p), tab("injuries")(p), p.win.blocks["tabs"].pages["injuries"].drains.selectRow(0),
                                    p.win.blocks["tabs"].pages["injuries"])[3])

    def spell_kind(p):
        edit(p)
        w = page("catalogs")(p)
        for i in range(w.page.types.count()):
            w.page.types.setCurrentIndex(i)
            pump(1)
            if w.page.kind.currentData() == "spells":
                break
        w.page.table.selectRow(0)
        pump()
        return w
    m.go("window:PageWindow:catalogs", spell_kind)

    def my_status(p):
        w = page("statuses")(p)
        r = next((i for i, x in enumerate(w.page.rows) if "haste" in str(x)), 0)
        w.page.table.selectRow(r)
        pump()
        return w
    m.go("window:PageWindow:statuses", my_status)

    def rest(p):
        change(p, hp_current=1, bp_current=5, mana_current=0, trauma=5)
        r = tab("class") and page("rest")(p)
        return pr.opened(p, lambda: r.page.act("short"), QDialog)
    m.go("window:ShortRestDialog", rest)
    m.go("window:PageWindow:rest", page("rest"))


if __name__ == "__main__":
    pm.main()
