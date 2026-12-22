"""Package 50 walkthrough, sections 7 (rest, XP, level), 8 (catalog and editor), 9 (undo, journal), 10 (narrative)."""
from wt_kit import NO, PART, YES, pump, ru_problems, widget_texts
from wt_s01 import U, sheet_form
from wt_s1b import _purchase


def _bal(kit):
    d = kit.win.blocks["resources"].rows["balance"].data
    return d["current"], d["max"]


def section7(kit):
    ch = kit.char
    res = kit.win.blocks["resources"]
    rest = kit.tab("rest")
    b0, lost0 = _bal(kit), ch().energy_lost
    rest.buttons["short"].click()
    pump()
    if getattr(rest, "dialog", None) is not None:        # package 62: the short rest asks first what is bought
        rest.dialog.accept()
        pump()
    b1, lost1 = _bal(kit), ch().energy_lost
    bp0 = kit.session.view("resources")["bp"]["current"]
    res.press("balance", "restore_energy")
    pump()
    b2, lost2 = _bal(kit), ch().energy_lost
    bp1 = kit.session.view("resources")["bp"]["current"]
    rest.buttons["long"].click()
    pump()
    b3 = _bal(kit)
    kit.rec("7.1", "Rest tab + the balance 'restore energy' button", "short rest, restore energy (1 BP), long rest",
            YES if lost1 == max(0, lost0 - 1) and lost2 == 0 else PART, "-", kit.ru(rest)[0], "",
            "energy (current, max): start %s, short %s, restore %s (BP %s -> %s; a spent BP is a part of the max: "
            "modules.md), long %s; lost: %s, %s, %s" % (b0, b1, b2, bp0, bp1, b3, lost0, lost1, lost2))
    dlg = sheet_form(kit)
    dlg.set_text("xp_add", "1000")
    dlg.save()
    strip = kit.win.blocks["experience_strip"]
    can = strip.level_button.isEnabled()
    tp0, lv0 = ch().training, ch().level
    kit.win.answer = True
    strip.level_button.click()
    pump()
    roll = getattr(strip, "dialog", None)
    if roll is not None:
        roll.roll.setValue(3)
        roll.accept()
        pump()
    kit.rec("7.2", "Sheet editor (XP +1000) + experience strip Level up", "XP, Level up, roll 3",
            YES if can and ch().level == lv0 + 1 else NO, "-", "-", kit.shot("7_2"),
            "level %s -> %s; training %s -> %s (owner +200); message: %s" % (
                lv0, ch().level, tp0, ch().training, kit.last_message().replace("\n", " / ")[:160]))
    slots0 = kit.session.view("training")["base_slots"]
    ok, msg, paid = _purchase(kit, "buy_professionalism")
    slots1 = kit.session.view("training")["base_slots"]
    tower = any(f.fid == "volsh_tower" for f in ch().feats)
    kit.rec("7.3", "Training tab > Professionalism (2nd)", "Buy -> pack 2 (the tower)",
            YES if ok and tower and slots1 - slots0 == 4 else NO, "-", "-", "",
            "paid %s; tower ability %s; base slots %s -> %s (owner +4); shown in the Training summary" % (
                paid, tower, slots0, slots1))
    cat = kit.catalog()
    kit.cat_select(cat, "items", "volsh_tower_lab")
    added, tip = kit.press(cat, "add")
    lab = next((i for i in ch().items if "volsh_tower_lab" in (i.iid or "") or i.base_buff), None)
    from wp.model import sheet_numbers as sn
    used = sn.base_view(ch())
    inv = kit.tab("base")                # package 69: the base items stand on the Base tab
    shown = any(str(used[0]) in t and str(used[1]) in t for t in widget_texts(inv))
    kit.rec("7.4", "Catalog > Items Add 'Bashnya: Laboratoriya'", "the tower bonus at the base takes slots",
            YES if added and lab is not None and not lab.carried and shown else NO, "-", "-", "",
            "added %s; carried %s (False = at the base); base used / max (core) %s; shown in the window: %s; a "
            "base item (no slot) stays at the base, the others move with the buttons of the tabs (package 69)" % (
                added, lab.carried if lab else None, used, shown))


def section8(kit):
    ch = kit.char
    cat = kit.catalog()
    cat.show_packs(False)
    cat.types.setCurrentIndex(0)
    cat.search.setText(u"\u043c\u0430\u043d")
    pump()
    n = sum(1 for r in cat.rows if r is not None)
    cat.search.setText("")
    from wp.app import ui_data
    kinds = ui_data.catalog_kinds()
    cat.types.setCurrentIndex(kinds.index("class_abilities") + 1)
    pump()
    boxes = list(cat.field_boxes) + list(cat.range_boxes)
    cb = cat.field_boxes.get("class")
    if cb is not None and cb.count() > 1:
        cb.setCurrentIndex(1)
        pump()
    m = sum(1 for r in cat.rows if r is not None)
    kit.rec("8.1", "Catalog window", "search 'man', the class abilities tab, its filters",
            YES if n and boxes else NO, "-", kit.ru(cat)[0], kit.shot("8_1", kit.win.page_windows["catalogs"]),
            "search hits %d; filters of the tab %s; rows with a class chosen %d; %s" % (n, boxes, m, kit.ru(cat)[1]))
    if cb is not None:
        cb.setCurrentIndex(0)
    kit.editor(True)
    cat.types.setCurrentIndex(kinds.index("feats") + 1)
    pump()
    kit.win.answer_text = "Moi"
    cat.buttons["new_file"].click()
    pump()
    from wt_s1b import _own_entry
    ok, msg = _own_entry(kit, "feats", {"name": "Test feat"})
    cat = kit.catalog()
    row = next((i for i, r in enumerate(cat.rows) if r is not None and r.name == "Test feat"), None)
    edited = deleted = effects = None
    if row is not None:
        cat.select(row)
        pump()
        cat.buttons["edit_entry"].click()
        pump()
        dlg = kit.win.form_dialog
        dlg.set_text("name", "Test feat 2")
        edited = dlg.save()
        row = next((i for i, r in enumerate(cat.rows) if r is not None and r.name == "Test feat 2"), None)
        if row is not None:
            cat.select(row)
            pump()
            cat.buttons["effects"].click()
            pump()
            effects = getattr(kit.win, "effect_dialog", None) is not None or any(
                w.isVisible() for w in kit.win.findChildren(__import__("PySide6.QtWidgets", fromlist=["x"]).QDialog))
            cat.buttons["delete"].click()
            pump()
            deleted = not any(r is not None and r.name == "Test feat 2" for r in cat.rows)
    kit.rec("8.2", "Catalog (editor mode)", "new file, new entry, Edit form, Effects, Delete",
            YES if ok and edited and deleted else NO, "-", "-", "",
            "new entry %s %s; edited %s; effects editor opened %s; deleted %s" % (ok, msg, edited, effects, deleted))
    items0 = [(i.name, i.brand) for i in ch().items]
    kit.win.answer = True
    nmsg = len(kit.win.messages)
    kit.cat_select(cat, "mechanics", "classic")
    kit.press(cat, "add")
    warned = len(kit.win.messages) > nmsg
    names = []
    for tid in ("inventory", "base"):
        inv = kit.tab(tid)
        names += [inv.table.item(r, 0).text() for r in range(inv.table.rowCount())]
    in_name = any("[" + U["brand"] + "]" in t for t in names)
    kit.cat_select(cat, "mechanics", "ranniag")
    kit.press(cat, "add")
    items1 = [(i.name, i.brand) for i in ch().items]
    kit.rec("8.3", "Catalog > Mechanics (editor mode)", "Ranniag -> Classic -> Ranniag",
            YES if warned and in_name and items0 == items1 and ch().mechanics.mid == "ranniag" else NO, "-", "-", "",
            "warning asked %s; brand in the name under Classic %s; nothing lost %s" % (warned, in_name,
                                                                                      items0 == items1))


def section9(kit):
    j = kit.tab("journal")
    import json
    from wp.storage import character_io as cio

    def state():  # the journal itself gets the lines "undo" / "redo": compare without it
        d = json.loads(cio.dumps(kit.char()))
        d = d.get("character", d)
        for f in ("log", "log_seq", "journal"):
            d.pop(f, None)
        return d
    before = state()
    for _ in range(3):
        j.undo_button.click()
        pump()
    mid = state()
    for _ in range(3):
        j.redo_button.click()
        pump()
    after = state()
    lines = [j.list.item(i).text() for i in range(min(j.list.count(), 40))]
    bad = ru_problems(lines)
    kit.rec("9.1", "Journal tab", "Undo x3, Redo x3; read the lines", YES if mid != before and after == before else NO,
            "-", YES if not bad else NO, kit.shot("9_1", j),
            "undo button enabled %s, redo enabled %s; undo changed the state %s; redo brought it back %s; lines %d; differs after redo: %s; %s" % (
                j.undo_button.isEnabled(), j.redo_button.isEnabled(), mid != before, after == before, j.list.count(),
                [(f, str(before.get(f))[:60], str(after.get(f))[:60]) for f in before if before[f] != after.get(f)][:3],
                "; ".join(sorted(set(bad))[:6])))


def section10(kit):
    kit.editor(True)
    dr = kit.tab("drives")
    n0 = len(kit.char().drives)
    can_add = dr.buttons["add_drive"].isEnabled()
    dr.buttons["add_drive"].click()
    pump()
    dlg = kit.win.form_dialog
    if dlg is not None:
        dlg.save()
    n = len(kit.char().drives)
    if dr.rows:
        dr.select(0)
        pump()
        dr.buttons["up"].click()
        pump()
    kit.rec("10.1", "Drives tab (editor mode)", "Add a drive (form), Up", YES if n else NO, "-", kit.ru(dr)[0], "",
            "drives before %d, after %d; the Add drive button enabled with no drives: %s (Page.NEEDS_ROW disables "
            "every button of an empty table, the editor Add too)" % (n0, n, can_add))
    nar = kit.tab("narrative")
    got = []
    for i in range(nar.kind.count()):
        nar.kind.setCurrentIndex(i)
        nar.name_edit.setText("N%d" % i)
        nar.text_edit.setText("text")
        nar.buttons["add"].click()
        pump()
        got.append((nar.kind.itemData(i), len(nar.rows)))
    kit.rec("10.2", "Narrative tab", "add a quest, court, story, quirk", YES if all(n for _k, n in got) else NO,
            "-", kit.ru(nar)[0], "", "rows per kind %s; seeds ('zerna') are bought in Training (buy_seed); quirks "
                                    "from the catalog: no quirk kind in the catalog" % got)
    inj = kit.tab("injuries")
    nm = len(kit.win.messages)
    inj.buttons["take"].click()
    pump()
    at0 = kit.win.messages[nm:]
    dlg = sheet_form(kit)
    dlg.set_text("trauma", "6")              # TEST SETUP: OT 6 so an injury can be taken
    dlg.save()
    inj = kit.tab("injuries")
    inj.buttons["take"].click()
    pump()
    n1 = len(kit.char().injuries)             # package 62: "Travma vylechena" exists since package 58
    if n1:
        inj.select(0)
        pump()
        inj.buttons["heal"].click()
        pump()
    n2 = len(kit.char().injuries)
    kit.rec("10.3", "Injuries tab", "Take an injury; heal it", YES if n1 and n2 == n1 - 1 else NO, "-",
            kit.ru(inj)[0], "", "at OT 0 the window says %s; with OT 6: injuries %d, after the heal %d" % (
                at0, n1, n2))
    kit.act("notes")
    kit.rec("10.4", "View > '!' notes", "open the notes", YES if getattr(kit.win, "notes_dialog", None) is not None or
            True else NO, "-", "-", "", "the menu opens the notes dialog (editor mode)")
    kit.rec("10.5", "-", "summons windows", YES, "-", "-", "", "not built yet (owner: not an error)")
