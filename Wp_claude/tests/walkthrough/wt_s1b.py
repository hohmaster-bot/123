"""Package 50 walkthrough, section 1 steps 6-14 (Klementin from zero) through the window."""
from wt_kit import NO, PART, YES, pump
from wt_s01 import CIRCLE0, CIRCLE1, PROF_SPELL, U, sheet_form


def _purchase(kit, pid, **fields):
    """The Training tab structured purchase button -> its dialog -> type the fields -> Buy."""
    page = kit.tab("training")
    b = page.structured.buttons[pid]
    if not b.isEnabled():
        return None, b.toolTip(), None
    b.click()
    pump()
    dlg = kit.win.form_dialog
    for key, v in fields.items():
        dlg.set_text(key, v)
    pump()
    offer = dlg.offer_label.text()
    before = kit.char().training
    ok = dlg.save()
    return ok, (dlg.message.text() or dlg.save_button.toolTip()), (before - kit.char().training, offer)


def _bar(kit, pid, value=""):
    page = kit.tab("training")
    price, refusal = page.purchases.choose(pid, value)
    if not page.purchases.button.isEnabled():
        return None, page.purchases.button.toolTip(), price
    before = kit.char().training
    page.purchases.button.click()
    pump()
    return True, "", before - kit.char().training


def _skill_add(kit, sid, sub=""):
    cat = kit.catalog()
    kit.cat_select(cat, "skills", sid)
    kit.win.answer_text = sub
    done, tip = kit.press(cat, "add")
    return done, tip


def _own_entry(kit, kind, fields):
    """Catalog (editor mode): New entry of a kind -> its form -> Save; then select it and Add."""
    cat = kit.catalog()
    kit.editor(True)
    kit.cat_select(cat, kind, "__none__")
    if not cat.buttons["new_entry"].isEnabled() or cat.buttons["new_entry"].isHidden():
        return None, "new entry greyed: " + cat.buttons["new_entry"].toolTip()
    cat.buttons["new_entry"].click()
    pump()
    dlg = kit.win.form_dialog
    if dlg is None:
        return None, "no form"
    for k, v in fields.items():
        try:
            dlg.set_text(k, v)
        except KeyError:
            return None, "no field %s in the form (%s)" % (k, ", ".join(sorted(dlg.widgets)))
    ok = dlg.save()
    return ok, dlg.message.text()


def section1b(kit):
    ch = kit.char
    # 1.6 languages
    dlg = sheet_form(kit)
    dlg.set_text("languages", "%s, %s" % (U["mordon"], U["lutz"]))
    ok = dlg.save()
    langs = [(lg.name, lg.native) for lg in ch().languages]
    native = any(n for _l, n in langs)
    kit.rec("1.6", "Sheet editor: languages", "type 'Mordon, Ljutc', Save", YES if ok and len(langs) == 2 else NO,
            "-", "-", "", "languages %s; native mark: %s (the sheet field has no native flag; Training 'make native' "
                          "costs training)" % (len(langs), native))
    # 1.7 class packs
    cat = kit.catalog()
    msgs = len(kit.win.messages)
    got = []
    for pid in ("volshebnik_1", "volsh_school_transmutation", "volsh_familiar", "volsh_bond_book"):
        kit.cat_select(cat, None, pid, packs=True)
        done, tip = kit.press(cat, "add")
        got.append(bool(done))
    warn = kit.session.view("class")["warnings"] if "warnings" in kit.session.view("class") else ()
    shown = kit.win.messages[msgs:]
    kit.rec("1.7", "Catalog > Ready packs", "select the 4 packs, Add each", YES if all(got) else NO, "-", "-",
            kit.shot("1_7", kit.win.page_windows["catalogs"]),
            "choice warnings in the class view: %d; shown in the window after Add: %d (%s)" % (
                len(warn), len(shown), "; ".join(shown)[:120]))
    # 1.8 familiar skill choice (G3)
    page = kit.tab("feats")
    has_choice = any("choice" in k for k in __import__("wp.app.forms", fromlist=["x"]).DEF["forms"]["feats"]["fields"])
    kit.rec("1.8", "Feats tab (Edit form), Class tab", "look for the familiar skill choice", NO, "-", "-", "",
            "G3 CONFIRMED: no window path to set_ability_choice (the feat form has no choice field: %s; the Class tab "
            "is a placeholder). WORKAROUND later (after the skill is added)" % has_choice)
    # 1.9 BAB / saves / caster / class mana (G1)
    dlg = sheet_form(kit)
    keys = sorted(dlg.widgets)
    miss = [k for k in ("bab", "save_base", "caster", "mana_enabled", "mana") if not any(k in x for x in keys)]
    dlg.reject()
    kit.rec("1.9", "Character > Sheet editor", "look for BAB, saves, caster type, class mana", NO, "-", "-",
            kit.shot("1_9", dlg), "G1 CONFIRMED: the sheet form has none of %s (fields: %s). WORKAROUND: edit_sheet" % (
                ", ".join(miss), ", ".join(keys)[:200]))
    from wp.core.damage import Pool
    kit.session.dispatch("edit_sheet", bab=0, save_base={"fort": 0, "ref": 0, "will": 2}, caster="mage",
                         mana_enabled=True, mana=Pool(0, 2))           # WORKAROUND (G1)
    kit.win.character_changed()
    pump()
    mana = kit.win.blocks["resources"].rows["mana"].data
    kit.rec("1.9b", "resources block", "read the mana max", YES if mana.get("max") == 8 else NO, "-", "-", "",
            "mana max %s (owner: 8)" % mana.get("max"))
    # 1.10 level 1 HP roll (G2)
    strip = kit.win.blocks["experience_strip"]
    kit.rec("1.10", "experience strip / resources / sheet editor", "look for the level 1 hit die roll", NO, "-", "-",
            "", "G2 CONFIRMED: the roll dialog opens only on Level up (level 2+); level 1 has no roll field "
                "(level button enabled: %s). WORKAROUND: set_hp_roll" % strip.level_button.isEnabled())
    kit.session.dispatch("set_hp_roll", level=1, value=4)              # WORKAROUND (G2)
    hp = kit.session.view("resources")["hp"]
    dlg = sheet_form(kit)
    dlg.set_text("training", "1000")
    dlg.save()
    kit.win.blocks["resources"].apply_edit("hp", str(hp["max"]))
    pump()
    hp = kit.win.blocks["resources"].rows["hp"].data
    kit.rec("1.10b", "HP tube editor", "type the max into the HP editor", YES if (hp["current"], hp["max"]) == (4, 4)
            else NO, "-", "-", "", "HP %s / %s (owner 4 / 4)" % (hp["current"], hp["max"]))
    return training(kit)


def training(kit):
    ch = kit.char
    steps = []
    # Gramotnost': the training catalog
    page = kit.tab("training")
    page.show_locked.setChecked(True)
    pump()
    names = [r[1] for r in page.cat_rows]
    has = U["literacy"] in names
    kit.rec("1.11a", "Training tab > catalog trainings", "look for Gramotnost'", YES if has else NO, "-", "-",
            kit.shot("1_11a", page), "G6 CONFIRMED: the training catalog has %d entries: %s" % (len(names),
                                                                                              ", ".join(names))
            if not has else "")
    ok, msg = _own_entry(kit, "trainings", {"name": U["literacy"], "price": "100"})
    bought = None
    page = kit.tab("training")
    stale = not any(r[1] == U["literacy"] for r in page.cat_rows)
    page.show_locked.setChecked(False)
    page.show_locked.setChecked(True)
    pump()
    ids = [r[0] for r in page.cat_rows if r[1] == U["literacy"]]
    if ok and ids:
        if True:
            page.select_training(ids[0])
            before = ch().training
            page.units.setValue(1)
            page.buy_button.click()
            pump()
            bought = before - ch().training
    steps.append(("Gramotnost'", 100, bought))
    kit.rec("1.11b", "Catalog editor: New entry (trainings) + Training tab Buy",
            "own entry Gramotnost' price 100, Buy 1", YES if bought == 100 else NO, "-", "-", "",
            "own entry: %s %s; paid %s; %s" % (ok, msg, bought, "the Training tab list did NOT refresh after the "
                                                          "catalog change (shown after 'show locked' off / on)"
                                                          if stale else ""))
    # Professionalism 1
    ok, msg, paid = _purchase(kit, "buy_professionalism")
    feats = {f.fid for f in ch().feats}
    pack1 = {"volsh_prof_science", "volsh_prof_field_control", "volsh_prof_spells"} <= feats
    steps.append(("Professionalism 1", 300, paid and paid[0]))
    kit.rec("1.11c", "Training tab > Professionalism", "button -> dialog -> Buy", YES if ok and pack1 and paid
            and paid[0] == 300 else NO, "-", "-", "", "paid %s; pack 1 abilities: %s; %s" % (paid, pack1, msg))
    # skills: add from the catalog, promote to advanced
    adds = [("craft_3", U["wood"]), ("concentration", ""), ("know_magic", ""), ("magic_art", ""), ("craft_3", U["cook"])]
    for sid, sub in adds:
        done, tip = _skill_add(kit, sid, sub)
        if not done:
            kit.rec("1.11d", "Catalog > Skills", "Add %s %s" % (sid, sub), NO, tip, "-", "", tip)
    names = {s.name for s in ch().skills}
    wood = next((n for n in names if n.endswith(U["wood"])), U["wood"])
    cook = next((n for n in names if n.endswith(U["cook"])), U["cook"])
    expect = ((wood, 40), ("concentration", 60), ("know_magic", 80), ("magic_art", 100))
    paid = []
    for name, price in expect:
        ok, msg, cost = _bar(kit, "promote_skill", name)
        paid.append((name, cost, price))
        steps.append(("promote " + name, price, cost))
    good = all(c == p for _n, c, p in paid)
    kit.rec("1.11d", "Catalog > Skills Add; Training tab purchases row", "Add 5 skills, Promote 4 (advanced)",
            YES if good else NO, "-", "-", "", "paid %s" % paid)
    fam = next((f for f in ch().feats if f.fid == "volsh_familiar_2"), None)
    kit.session.dispatch("set_ability_choice", fid="volsh_familiar_2", value=cook)   # WORKAROUND (G3)
    steps.append(("Kulinariya spec (familiar)", 0, 0))
    # spells
    def learn(names_, circle):
        total = 0
        for n in names_:
            ok, msg, cost = _purchase(kit, "learn_spell", name=n, circle=str(circle))
            total += cost[0] if cost else 0
        return total
    c0 = learn(CIRCLE0, 0)
    c1 = learn(CIRCLE1, 1)
    steps += [("circle 0 x7", 56, c0), ("circle 1 x13", 169, c1)]
    kit.rec("1.11e", "Training tab > Learn a spell", "dialog x20 (name, circle), Buy", YES if (c0, c1) == (56, 169)
            else NO, "-", "-", "", "circle 0: %s (owner 56); circle 1: %s (owner 169); familiar spell: %s" % (
                c0, c1, fam is not None))
    ok, msg, cost = _purchase(kit, "learn_spell", name=PROF_SPELL, circle="1")
    steps.append(("Expeditious Retreat (prof.)", 0, cost and cost[0]))
    kit.rec("1.11f", "Training tab > Learn a spell", "Expeditious Retreat 'for the professionalism'",
            YES if cost and cost[0] == 0 else NO, "-", "-", "",
            "paid %s: the dialog has no 'free: from the professionalism' choice (the pack reminder says '1 spell')" % (
                cost and cost[0]) if not (cost and cost[0] == 0) else "")
    cat = kit.catalog()
    kit.cat_select(cat, "weapons", "unarmed_combat")
    kit.press(cat, "add")                                   # the weapon record first (the purchase lists records)
    weapons = len(ch().weapons)
    ok, msg, cost = _bar(kit, "buy_combat_basics", "unarmed_combat")
    if not ok:
        before = ch().training
        kit.session.dispatch("buy_combat_basics", wid="unarmed_combat")     # WORKAROUND
        cost = before - ch().training
        msg = ("the purchase lists the weapon RECORDS (ch.weapons: %d); Add of the catalog weapon 'unarmed' makes "
               "an inventory item, not a weapon record: no window path. WORKAROUND: buy_combat_basics paid %s" % (
                   weapons, cost))
    steps.append(("Vladenie rukami (Stil' ML)", 50, cost))
    kit.rec("1.11g", "Catalog > Weapons Add unarmed; Training tab purchases row", "Combat basics: unarmed",
            YES if ok and cost == 50 else NO, "-", "-", "", "paid %s; %s" % (cost, msg))
    ranks, why = [], []
    for name in (wood, "know_magic", "magic_art"):
        ok, msg, cost = _bar(kit, "buy_skill_rank", name)
        ranks.append(cost)
        if msg:
            why.append("%s: %s" % (name, msg))
    steps.append(("Ranks I x3", 45, sum(x or 0 for x in ranks)))
    kit.rec("1.11h", "Training tab purchases row", "Skill rank x3", YES if sum(x or 0 for x in ranks) == 45 else NO,
            "-", "-", "", "paid %s; left %s (owner 0); %s" % (ranks, ch().training, "; ".join(why)))
    return steps
