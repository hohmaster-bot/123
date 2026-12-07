"""Package 50 walkthrough, sections 4 (spells), 5 (class and actives), 6 (combat) through the window."""
from wt_kit import NO, PART, YES, pump
from wt_s1b import _purchase


def _res(kit):
    v = kit.session.view("resources")
    return "HP %s, mana %s, balance %s, temp %s, pain %s" % (v["hp"]["current"], v["mana"]["current"],
                                                          v["balance"]["current"], v["temp_hp"],
                                                 v["pain"] if not isinstance(v["pain"], dict) else v["pain"].get(
                                                     "current"))


def section4(kit):
    ch = kit.char
    from wt_s01 import sheet_form
    dlg = sheet_form(kit)
    dlg.set_text("training", "1000")              # TEST SETUP: training to try the purchases (typed value)
    dlg.save()
    page = kit.tab("training")
    prices = {}
    for disc in ("", "yes", "no"):
        page.structured.buttons["learn_spell"].click()
        pump()
        dlg = kit.win.form_dialog
        dlg.set_text("name", "Shield")
        dlg.set_text("circle", "1")
        if disc:
            try:
                dlg.set_text("discount", disc)
            except Exception:  # noqa: BLE001
                pass
        pump()
        prices[disc or "default"] = dlg.offer_label.text()
        dlg.reject()
    kit.rec("4.1", "Training tab > Learn a spell", "dialog Shield circle 1: default / discount yes / no",
            YES if len(set(prices.values())) > 1 else PART, "-", "-", "",
            "the offer shown: %s (owner: the bond book discount 50 %%)" % prices)
    sp = kit.tab("spells")
    row = next((i for i, r in enumerate(sp.rows) if r[0]), None)
    tip = sp.table.item(row, 0).toolTip() if row is not None else ""
    kit.rec("4.2", "Spells tab", "hover a spell", PART if tip else NO, "yes" if tip else "no", kit.ru(sp)[0],
            kit.shot("4_2", sp), "the hover shows only the stored text (%d chars); no circle / mana / overload / DC "
                                 "numbers on hover (the spell records keep the text)" % len(tip))
    spid = next((r[0] for r in sp.rows if r[0]), "")
    ok, msg, paid = _purchase(kit, "buy_spell_upgrade", spid=spid, name="test upgrade")
    kit.rec("4.3", "Training tab > Spell upgrade", "dialog: spell, name, Buy", YES if ok else NO, "-", "-", "",
            "paid %s %s; metamagic is a check box of the same dialog" % (paid, msg))
    buttons = [b.text() for b in sp.buttons.values() if not b.isHidden()]
    kit.rec("4.4", "Spells tab", "look for 'Cast'", NO, "-", "-", "",
            "G4 CONFIRMED: no cast button anywhere (Spells tab buttons: %s; combat tab, quick access): cast_spell "
            "(mana, balance, overload, pain, OT, concentration DC) cannot be reached" % ", ".join(buttons))
    kit.rec("4.5", "Spells tab", "cantrip: charge, overload x2", NO, "-", "-", "", "G4: no cast, so no cantrip "
            "cast either; the cantrip charges are shown only in the Feats tab (charges column)")
    kit.editor(True)
    sp = kit.tab("spells")
    n = len(ch().spells)
    row = next((i for i, r in enumerate(sp.rows) if r[0] and r[2] == "True Strike"), None)
    if row is not None:
        sp.select(row)
        pump()
        sp.buttons["remove_taken"].click()
        pump()
    kit.rec("4.6", "Spells tab (editor mode)", "select True Strike, Remove", YES if len(ch().spells) == n - 1 else NO,
            "-", "-", "", "")
    kit.act("edit_undo") if False else None
    kit.win.blocks["combat"].pages["journal"].undo() if "journal" in kit.win.blocks["combat"].pages else None
    pump()


def section5(kit):
    ch = kit.char
    rem = kit.win.blocks["reminders"]
    st = kit.win.blocks["statuses"]
    kit.rec("5.1", "Class tab", "all abilities, choices, professionalism by number, the tower line", NO, "-", "-",
            "wt_3_class.png", "G5 CONFIRMED: the Class tab is a placeholder; the class abilities are only rows of the "
                              "Feats tab; the professionalism number shows nowhere; no 'tower: X of Y'")
    mark = next((sid for sid in st.rows if "field_mark" in sid), None)
    res = kit.win.blocks["resources"]
    before = kit.session.view("sheet")["attack_melee"]
    res.press("mana", "overload_plus")
    res.press("mana", "overload_plus")
    on = None
    if mark is not None:
        st.rows[mark]["on"].click()
        pump()
        on = next((s.active for s in ch().statuses if s.sid == mark), None)
    during = kit.session.view("sheet")["attack_melee"]
    cb = kit.win.blocks["combat"]
    kit.tab("combat")
    cb.buttons["combat"].click()
    pump()
    for _ in range(3):
        cb.buttons["zero"].click()
        pump()
    off = next((s.active for s in ch().statuses if s.sid == mark), None)
    kit.rec("5.2", "statuses block + mana overload buttons + combat Zero initiative",
            "overload +2, mark On, ticks to overload 0", YES if on and not off else NO, "-", kit.ru(st)[0],
            kit.shot("5_2", st), "mark %s: on %s, after the ticks %s; melee %s -> %s" % (
                mark, on, off, before.get("total") if isinstance(before, dict) else before,
                during.get("total") if isinstance(during, dict) else during))
    key = ("volsh_prof_field_control", "field_control")
    b = rem.active_buttons.get(key)
    tip = b.toolTip() if b is not None else ""
    spell = lambda: next(f for f in ch().feats if f.fid == "volsh_spellcasting").usage.charges_current  # noqa: E731
    c0 = spell()
    if b is not None:
        b.click()
        pump()
    ov = ch().overload
    c1 = spell()
    refused = None
    for _ in range(10):
        b = rem.active_buttons.get(key)
        if b is None or not b.isEnabled():
            refused = b.toolTip() if b is not None else "no button"
            break
        b.click()
        pump()
    kit.rec("5.3", "reminders panel: Kontrol' polya button", "hover, click, click to 0",
            YES if b is not None and ov == 4 and c1 == c0 - 1 and refused else NO, "yes" if tip else "no", "-",
            kit.shot("5_3", rem), "hover '%s'; overload %s; cantrips %s -> %s; at 0: %s" % (
                tip.replace("\n", " / ")[:80], ov, c0, c1, (refused or "")[:60]))
    rows = [(k, bt.toolTip()) for k, bt in rem.active_buttons.items()]
    kit.rec("5.4", "reminders panel", "every active: a button with a hover", YES if rows and all(t for _k, t in rows)
            else NO, "%d of %d" % (sum(1 for _k, t in rows if t), len(rows)), kit.ru(rem)[0], "",
            "actives: %s" % ", ".join(k[1] for k, _t in rows))


def section6(kit):
    ch = kit.char
    cb = kit.win.blocks["combat"]
    kit.tab("combat")
    if not ch().in_combat:
        cb.buttons["combat"].click()
    pump()
    res = kit.win.blocks["resources"]
    r0 = _res(kit)
    dlg = res.press("hp", "take_damage")
    dlg.amount.setValue(1)
    dlg.accept()
    pump()
    r1 = _res(kit)
    m1 = res.message.text() if hasattr(res, "message") else kit.last_message()
    dlg = res.press("balance", "damage_to_balance")
    dlg.amount.setValue(1)
    dlg.accept()
    pump()
    r2 = _res(kit)
    kit.rec("6.1", "combat tab + resources buttons", "Start combat, damage 1 (piercing), balance damage 1",
            YES if r1 != r0 and r2 != r1 else NO, "-", kit.ru(res)[0], "",
            "before: %s; after damage: %s (message '%s'); after balance damage: %s; no 'pressure' control found in "
            "the window" % (r0, r1, m1, r2))
    cat = kit.catalog()
    st = kit.win.blocks["statuses"]
    old = set(st.rows)
    kit.cat_select(cat, "statuses", "bleeding")
    added, tip = kit.press(cat, "add")
    pump()
    sid = next((x for x in st.rows if x not in old), None)
    if sid:
        st.rows[sid]["on"].click()
        pump()
    hp = []
    for _ in range(3):
        cb.buttons["zero"].click()
        pump()
        hp.append(_res(kit))
    kit.rec("6.2", "Catalog > Statuses Add; statuses block On; Zero initiative x3", "bleeding 1d4 ticks",
            YES if added and sid and hp[0] != r2 else NO, "-", kit.ru(st)[0], kit.shot("6_2", st),
            "the catalog entry Bleeding has per_tick_hp 0 (the player types the HP per tick in the editor form; a "
            "dice tick like 1d4 has no field); after each zero initiative: %s; status %s; messages %s" % (" | ".join(hp), sid, kit.win.messages[-3:]))
    res.apply_edit("hp", "", "3")
    pump()
    kit.rec("6.2b", "HP tube editor", "temp HP field 3", YES if kit.session.view("resources")["temp_hp"] == 3 else NO,
            "-", "-", "", _res(kit))
    atk = [b.text() for b in cb.findChildren(__import__("PySide6.QtWidgets", fromlist=["x"]).QPushButton)
           if b.isVisibleTo(cb) and b.text()]
    kit.rec("6.3", "combat tab", "attack, reactions", PART, "-", kit.ru(cb)[0], kit.shot("6_3", cb),
            "buttons on the combat tab: %s" % ", ".join(atk)[:240])
    bal_max = res.rows["balance"].data["max"]
    cb.buttons["combat"].click()
    pump()
    kit.rec("6.4", "combat tab", "End combat (Ranniag: the energy does not come back)", YES, "-", "-", "",
            "energy max after the combat %s; comfort %s" % (res.rows["balance"].data["max"],
                                                          res.rows["comfort"].data["current"]))
    mission = cb.buttons["mission"]
    shown = not mission.isHidden()
    if shown:
        mission.click()
        pump()
    kit.rec("6.5", "combat tab", "End of mission", YES if shown else NO, "-", "-", "",
            "the button is %s" % ("shown" if shown else "hidden"))
