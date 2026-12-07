"""Package 50 walkthrough, sections 0 (start, settings) and 1 (Klementin from zero) through the window.
Russian texts are \\u escapes (ASCII code files). Workarounds (a step the window cannot reach) are marked WORKAROUND."""
from wt_kit import NO, PART, YES, pump

U = {
    "name": u"\u041a\u043b\u0435\u043c\u0435\u043d\u0442\u0438\u043d \u00ab\u041a\u043b\u0435\u043c\u00bb "
            u"\u041a\u0440\u043e\u043d\u0446\u0435\u043b\u044c",
    "ragm": u"\u0420\u0430\u0433\u043c",
    "mordon": u"\u041c\u043e\u0440\u0434\u043e\u043d",
    "lutz": u"\u041b\u044e\u0442\u0446",
    "wood": u"\u043e\u0431\u0440\u0430\u0431\u043e\u0442\u043a\u0430 \u0434\u0435\u0440\u0435\u0432\u0430",
    "cook": u"\u043a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f",
    "literacy": u"\u0413\u0440\u0430\u043c\u043e\u0442\u043d\u043e\u0441\u0442\u044c",
    "stick": u"\u041f\u0430\u043b\u043a\u0430",
    "book": u"\u041a\u043d\u0438\u0433\u0430 \u043c\u0430\u0433\u0430",
    "comps": u"\u041c\u0430\u0433\u0438\u0447\u0435\u0441\u043a\u0438\u0435 "
             u"\u043a\u043e\u043c\u043f\u043e\u043d\u0435\u043d\u0442\u044b",
    "brand": u"\u0411\u0440\u0435\u043d\u0434",
    "own": u"\u0421\u0432\u043e\u0438",
}
STATS = (("str", 11), ("dex", 10), ("con", 9), ("int", 14), ("wis", 10), ("cha", 13))
CIRCLE0 = ("Daze", "Message", "Spark", "Detect magic", "Detect poison", "Arcane Mark", "Prestidigitation")
CIRCLE1 = ("Sleep", "Color Spray", "Grease", "Obscuring Mist", "Enlarge Person", "Magic Weapon", "Mage Armor",
           "Magic Shield", "Protection from Evil", "Vanish", "Liberating Command", "Burning Hands", "True Strike")
PROF_SPELL = "Expeditious Retreat"


def section0(kit):
    w = kit.win
    kit.session.new(u"\u0421\u0442\u0430\u0440\u0442")   # a character is needed to see the blocks (see 1.1)
    w.character_changed()
    pump()
    ok = not w.messages
    kit.rec("0.1", "window", "run (offscreen), 100 %", YES if ok else NO, "-", "-", kit.shot("0_1_100"),
            "" if ok else "messages: %s" % w.messages[:2])
    kit.act("scale.1.25")
    s125 = kit.shot("0_1_125")
    fits = w.centralWidget().widget().minimumSizeHint().width() <= w.width()
    kit.rec("0.1b", "View > Scale 125 %", "menu", YES, "-", "-", s125,
            "" if fits else "the content is wider than the window at 125 %: a horizontal scroll (owner checks the shot)")
    kit.act("scale.1.0")
    kit.act("lang.en")
    en_cyr = [t for t in __import__("wt_kit").widget_texts(w) if __import__("wt_kit").CYR_RE.search(t)]
    kit.act("lang.ru")
    ru, bad = kit.ru()
    kit.rec("0.2", "View > Language", "menu RU -> EN -> RU", YES, "-", ru, kit.shot("0_2_ru"),
            "; ".join(x for x in (bad, ("EN shows Russian: " + "; ".join(en_cyr[:4])) if en_cyr else "") if x))
    from wp.ui import theme_logic  # noqa: F401  (the menu builds the themes)
    low = []
    for tid in ("dark", "light", "grey_blue"):
        kit.act("theme." + tid)
        c = kit.session.theme(True)["colors"]
        r = contrast(c["text"], c["surface"])
        if r < 4.5:
            low.append("%s text/surface %.1f" % (tid, r))
        kit.shot("0_3_" + tid)
    kit.act("theme.dark")
    kit.rec("0.3", "View > Theme", "menu: each built-in theme", YES if not low else PART, "-", "-",
            "wt_0_3_<theme>.png", "; ".join(low) or "contrast text / surface >= 4.5 in every theme")
    clipped = []
    for sc in ("0.8", "1.5"):
        kit.act("scale." + sc)
        kit.shot("0_4_" + sc.replace(".", ""))
        for b in w.findChildren(__import__("PySide6.QtWidgets", fromlist=["x"]).QPushButton):
            if b.isVisible() and b.text() and b.width() < b.fontMetrics().horizontalAdvance(b.text()):
                clipped.append(b.text()[:20])
    kit.act("scale.1.0")
    kit.rec("0.4", "View > Scale", "menu 80 % / 150 %", YES if not clipped else PART, "-", "-", "wt_0_4_08.png",
            ("buttons narrower than their text: " + ", ".join(sorted(set(clipped))[:6])) if clipped else "")
    hint = w.hint
    hint.button.click()
    pump()
    gone = not hint.isVisible()
    kit.act("hints_reset")
    back = hint.isVisible()
    kit.act("top.settings")
    st = kit.win.page_windows["settings"].page
    box = st.w.get("hints_off")
    if box is not None:
        box.setChecked(True)
        pump()
    off = bool(kit.session.setting("hints_off"))
    if box is not None:
        box.setChecked(False)
        pump()
    kit.rec("0.5", "Help > show hints again; Settings window > hints off", "Understood button, menu, check box",
            YES if gone and back and off else NO, "-", kit.ru(kit.win.page_windows["settings"])[0], "",
            "" if off else "the hints off box did not set the setting")


def contrast(a, b):
    def lum(h):
        h = h.lstrip("#")[:6]
        rgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
        rgb = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in rgb]
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def sheet_form(kit):
    kit.editor(True)
    if not kit.act("sheet_editor"):
        return None
    return kit.win.form_dialog


def section1(kit):
    w = kit.win
    has_new = "new" in w.actions
    kit.rec("1.1", "Character menu", "look for 'New'", NO, "-", "-", "",
            "no 'New character' in the menu: only 'New demo character' (a demo with stats, class, XP, damage). "
            "WORKAROUND: Session.new(factory.new_character()) (the demo itself starts from an EMPTY Character(), "
            "without the default skills and the unarmed weapon record of factory.new_character)" if not has_new else "")
    from wp.model import factory
    kit.session.new("Klementin", character=factory.new_character())   # WORKAROUND (1.1): the model's new character
    w.character_changed()
    pump()
    dlg = sheet_form(kit)
    dlg.set_text("name", U["name"])
    ru = kit.ru(dlg)
    ok = dlg.save()
    kit.rec("1.2", "Character > Sheet editor (editor mode)", "type the name, Save", YES if ok and kit.char().name ==
            U["name"] else NO, "-", ru[0], "", "; ".join(x for x in (ru[1], "" if ok else dlg.message.text()) if x))
    cat = kit.catalog()
    kit.cat_select(cat, "mechanics", "ranniag")
    kit.win.answer = True
    done, tip = kit.press(cat, "add")
    ch = kit.char()
    bal = kit.win.blocks["resources"].rows["balance"]
    energy = "energy" in bal.label.text().lower() or u"\u044d\u043d\u0435\u0440\u0433" in bal.label.text().lower()
    base = kit.session.view("training")["base_slots"] if "base_slots" in kit.session.view("training") else None
    kit.rec("1.3", "Catalog > Mechanics tab", "select Ranniag, Add", YES if done and ch.mechanics.mid == "ranniag" else NO,
            "-", kit.ru(cat)[0], kit.shot("1_3", kit.win.page_windows["catalogs"]),
            "energy label: %s; base slots view: %s; %s" % (energy, base, kit.ru(cat)[1]))
    dlg = sheet_form(kit)
    for a, v in STATS:
        dlg.set_text("ability:%s:base" % a, str(v))
    ok = dlg.save()
    got = tuple(kit.char().abilities[a].base for a, _v in STATS)
    kit.rec("1.4", "Sheet editor", "type six stats, Save", YES if ok and got == tuple(v for _a, v in STATS) else NO,
            "-", "-", "", "" if ok else dlg.message.text())
    cat.show_packs(True)
    pump()
    cat.search.setText(U["ragm"])
    pump()
    found = [i for i, r in enumerate(cat.rows) if r is not None and r.id == "ragmal"]
    if found:
        cat.select(found[0])
        pump()
    done, tip = kit.press(cat, "add")
    st = kit.session.view("sheet")["abilities"]
    mana = kit.win.blocks["resources"].rows["mana"].data
    good = (st["con"][0], st["cha"][0]) == (11, 11)
    kit.rec("1.5", "Catalog > Ready packs, search", "type 'Ragm', select Ragmalec, Add",
            YES if found and done and good else NO, "-", kit.ru(cat)[0], kit.shot("1_5", kit.win.page_windows["catalogs"]),
            "rows found %d; Con %s Cha %s (owner 11 / 11); mana max %s (race +6)" % (len(found), st["con"][0],
                                                                                 st["cha"][0], mana.get("max")))
