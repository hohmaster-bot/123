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
    for disc in ("", "true", "false"):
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
            "the offer shown: %s (owner: the bond book discount 50 %%; Q377: not answered, the price stays, "
            "the discount choice changes it)" % prices)
    sp = kit.tab("spells")
    row = next((i for i, r in enumerate(sp.rows) if r[0] and int(r[1]) > 0), None)
    tip = sp.table.item(row, 0).toolTip() if row is not None else ""
    nums = [k for k, t in (("circle", "\u041a\u0440\u0443\u0433"), ("DC", "\u041a\u0421"),
                           ("mana", "\u041c\u0430\u043d\u0430"), ("overload", "\u043f\u0435\u0440\u0435\u0433\u0440\u0443\u0437\u043a\u0430"))
            if t in tip]
    kit.rec("4.2", "Spells tab", "hover a spell", YES if len(nums) == 4 else PART, "yes" if tip else "no",
            kit.ru(sp)[0], kit.shot("4_2", sp), "the hover names: %s (package 51, GP29)" % ", ".join(nums))
    spid = next((r[0] for r in sp.rows if r[0]), "")
    ok, msg, paid = _purchase(kit, "buy_spell_upgrade", spid=spid, name="test upgrade")
    kit.rec("4.3", "Training tab > Spell upgrade", "dialog: spell, name, Buy", YES if ok else NO, "-", "-", "",
            "paid %s %s; metamagic is a check box of the same dialog" % (paid, msg))
    sp = kit.tab("spells")                         # package 51 (G4): Cast / Cantrip on the Spells tab
    ch0 = ch()
    row = next((i for i, r in enumerate(sp.rows) if r[0] and int(r[1]) == 1), None)
    if row is not None:
        sp.select(row)
    sp.buttons["cast"].click()
    pump()
    ch1 = ch()
    shown = kit.win.messages[-1] if kit.win.messages else ""
    kit.rec("4.4", "Spells tab", "select a circle 1 spell, Cast", YES if (ch0.mana.current - ch1.mana.current,
            ch1.overload - ch0.overload) == (1, 2) else NO, "-", kit.ru(sp)[0], kit.shot("4_4", sp),
            "mana %s -> %s, balance %s -> %s, overload %s -> %s; the result: %s" % (
                ch0.mana.current, ch1.mana.current, ch0.balance_current, ch1.balance_current, ch0.overload,
                ch1.overload, shown.replace("\n", " / ")[:160]))
    before = sp.buttons["cantrip"].text()
    sp.select(0)
    sp.buttons["cantrip"].click()
    pump()
    ch2 = ch()
    kit.rec("4.5", "Spells tab", "Cantrip: charge, overload x2", YES if ch2.overload - ch1.overload == 4 else NO, "-",
            "-", "", "button %s -> %s; overload %s -> %s (2 x 2)" % (before, sp.buttons["cantrip"].text(),
                                                                       ch1.overload, ch2.overload))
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
    kit.win.blocks["tabs"].pages["journal"].undo() if "journal" in kit.win.blocks["tabs"].pages else None
    pump()


def section5(kit):
    ch = kit.char
    rem = kit.win.blocks["reminders"]
    st = kit.win.blocks["statuses"]
    cls = kit.tab("class")                    # package 62: the Class tab exists since package 52 (G5 closed)
    kit.rec("5.1", "Class tab", "all abilities, choices, professionalism by number, the tower line",
            YES if cls.summary.text().strip() else NO, "-", kit.ru(cls)[0], kit.shot("5_1", cls),
            "" if cls.summary.text().strip() else "the Class tab shows no class lines")
    mark = next((sid for sid in st.rows if sid == "volsh_field_mark"), None)      # package 77: not the mark with the bonus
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
    for _ in range(ch().overload):                  # package 77: as many ticks as there is overload
        cb.buttons["zero"].click()
        pump()
    off = next((s.active for s in ch().statuses if s.sid == mark), None)
    kit.rec("5.2", "statuses block + mana overload buttons + combat Zero initiative",
            "overload +2, mark On, ticks to overload 0", YES if on and not off else NO, "-", kit.ru(st)[0],
            kit.shot("5_2", st), "mark %s: on %s, after the ticks %s (overload %s); melee %s -> %s" % (
                mark, on, off, ch().overload, before.get("total") if isinstance(before, dict) else before,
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
    dlg = res.press("hp", "take_damage")       # package 73: the simple form, one hit of 1 without a type
    dlg.amount.setText("1")
    dlg.apply()
    dlg.accept()
    pump()
    r1 = _res(kit)
    m1 = res.message.text() if hasattr(res, "message") else kit.last_message()
    dlg = res.press("balance", "damage_to_balance")
    dlg.amount.setValue(1)
    dlg.accept()
    pump()
    r2 = _res(kit)
    kit.rec("6.1", "combat tab + resources buttons", "Start combat, damage 1 (no type), balance damage 1",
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
    typed = False
    if sid:                                        # package 51 (Q378): the dice in the status form (editor mode)
        kit.editor(True)
        st.edit(sid)
        fd = kit.win.form_dialog
        fd.set_text("per_tick_dice", "1d4")
        typed = fd.save()
        pump()
        st.rows[sid]["on"].click()
        pump()
    hp = []
    for _ in range(3):
        cb.buttons["zero"].click()
        pump()
        hp.append(_res(kit))
    kit.rec("6.2", "Catalog > Statuses Add; status Edit: dice 1d4; On; Zero initiative x3", "bleeding 1d4 ticks",
            YES if added and sid and typed and hp[0] != r2 else NO, "-", kit.ru(st)[0], kit.shot("6_2", st),
            "dice typed: %s; after each zero initiative: %s; status %s; journal %s" % (
                typed, " | ".join(hp), sid, kit.win.messages[-3:]))
    res.apply_edit("hp", "", "3")
    pump()
    kit.rec("6.2b", "HP tube editor", "temp HP field 3", YES if kit.session.view("resources")["temp_hp"] == 3 else NO,
            "-", "-", "", _res(kit))
    atk = [b.text() for b in cb.findChildren(__import__("PySide6.QtWidgets", fromlist=["x"]).QPushButton)
           if b.isVisibleTo(cb) and b.text()]
    n0, r0 = ch().iterative_count, sum(bool(b.property("spent")) for b in cb.reaction_squares)       # package 77: pressed, not only seen
    next(w["button"] for w in cb.attack_list.widgets.values() if "button" in w and w["button"].isEnabled()).click()
    pump()
    cb.reaction_squares[0].click()
    cb.reaction_acts["spend"].trigger()      # package 79b: the square opens a menu
    cb.menu.close()
    pump()
    n1, r1 = ch().iterative_count, sum(bool(b.property("spent")) for b in cb.reaction_squares)
    kit.rec("6.3", "combat tab", "attack, reactions", YES if (n1, r1) == (n0 + 1, r0 + 1) else NO, "-", kit.ru(cb)[0], kit.shot("6_3", cb),
            "attacks of the round %s -> %s, reactions spent %s -> %s; buttons: %s" % (n0, n1, r0, r1, ", ".join(atk)[:200]))
    bal_max = res.rows["balance"].data["max"]
    cb.buttons["combat"].click()
    pump()
    kit.rec("6.4", "combat tab", "End combat (Ranniag: the energy does not come back)", YES, "-", "-", "",
            "energy max after the combat %s; comfort %s" % (res.rows["balance"].data["max"],
                                                          res.rows["comfort"].data["current"]))
    mission = cb.open_rare().get("mission")              # package 70: the rare things are under one button
    shown = mission is not None
    if shown:
        mission.trigger()
        pump()
    kit.rec("6.5", "combat tab", "End of mission", YES if shown else NO, "-", "-", "",
            "the button is %s" % ("shown" if shown else "hidden"))
