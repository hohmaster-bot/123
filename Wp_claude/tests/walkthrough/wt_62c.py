"""Package 62: the walkthrough part c (after the combat) and d (the catalog), and run_all (all four parts).
Split from wt_62.py (the module size rule). Run through run_walkthrough.py (writes WALKTHROUGH_62.md).
"""
import wt_kit as k  # noqa: E402
from wt_kit import pump  # noqa: E402
from wt_62 import Steps, klementin, res, editor_sheet, cat_take, part_a, part_b  # noqa: F401,E402

# ------------------------------------------------------------------ c) after the combat
def part_c(kit, st):
    def short():
        rest = kit.tab("rest")
        bp0 = kit.char().bp_current
        dlg = rest.press("short")
        pump()
        if dlg is not None and hasattr(dlg, "stats"):
            if "str" in dlg.stats:
                dlg.stats["str"].setValue(1)
            dlg.accept()
            pump()
        return "BP %s -> %s; journal %s" % (bp0, kit.char().bp_current, kit.char().log[-1].command), \
            kit.char().log[-1].command == "short_rest"
    st.run("C.1", "Rest tab: \u041a\u043e\u0440\u043e\u0442\u043a\u0438\u0439 \u043e\u0442\u0434\u044b\u0445 (options), \u041f\u0440\u0438\u043c\u0435\u043d\u0438\u0442\u044c", "rest.md: +1 BP, the free heal", short)

    def long():
        kit.tab("rest").press("long")
        pump()
        ch = kit.char()
        from wp.model import derived_view as dv
        tired = [x.name for x in ch.statuses if x.active]
        return ("HP %s/%s, Str %s (damage %s), Dex %s (drain %s); active statuses %s" % (
            ch.hp_current, dv.hp_max(ch), dv.ability_current(ch, "str"), ch.abilities["str"].damage,
            dv.ability_current(ch, "dex"), ch.abilities["dex"].permanent, tired),
                ch.hp_current == dv.hp_max(ch) and ch.abilities["str"].damage == 0
                and ch.abilities["dex"].permanent == 1)
    st.run("C.2", "Rest tab: \u0414\u043e\u043b\u0433\u0438\u0439 \u043e\u0442\u0434\u044b\u0445", "rest.md: HP max, ability damage healed; stats.md: the drain stays; buffs.md: a status of N rounds stays "
           "until ticked or ended (the Fatigued aftermath -2 Str / Dex stays: Q444)",
           long)

    def injury():
        inj = kit.tab("injuries")
        n0 = len(kit.char().injuries)
        editor_sheet(kit, trauma=6)
        inj = kit.tab("injuries")
        inj.press("take")
        pump()
        n1 = len(kit.char().injuries)
        if n1:
            inj.select(0)
            pump()
            inj.press("heal")
            pump()
        n2 = len(kit.char().injuries)
        links = [b.text() for b in inj.rule_buttons]
        return "injuries %d -> %d -> %d; rule buttons %s" % (n0, n1, n2, links), n1 == n0 + 1 and n2 == n0 and links
    st.run("C.3", "Injuries tab: \u0412\u0437\u044f\u0442\u044c \u0442\u0440\u0430\u0432\u043c\u0443, \u0422\u0440\u0430\u0432\u043c\u0430 \u0432\u044b\u043b\u0435\u0447\u0435\u043d\u0430, \u00ab\u041f\u0440\u0430\u0432\u0438\u043b\u0430 \u0442\u0440\u0430\u0432\u043c\u00bb",
           "injuries.md: an injury for OT; healed; the rule document button", injury)

    def drain_off():
        inj = kit.tab("injuries")
        rows = list(inj.drain_rows)
        dlg = inj.remove_drain()
        if dlg is not None:
            dlg.accept()
            pump()
        from wp.model import derived_view as dv
        ch = kit.char()
        return "rows %s; Dex %s, drain %s" % (rows, dv.ability_current(ch, "dex"), ch.abilities["dex"].permanent), \
            bool(rows) and ch.abilities["dex"].permanent == 0 and not inj.drain_rows
    st.run("C.4", "Injuries tab: \u0418\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435 \u0445\u0430\u0440\u0430\u043a\u0442\u0435\u0440\u0438\u0441\u0442\u0438\u043a > \u0421\u043d\u044f\u0442\u044c \u0438\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435 1",
           "owner 2026-12-14: Dex back to 10, no balance back", drain_off)

    def cycle():
        kit.tab("combat")
        a0 = kit.char().attention if hasattr(kit.char(), "attention") else None
        kit.win.blocks["combat"].open_rare()["cycle"].trigger()
        pump()
        a1 = kit.char().attention if hasattr(kit.char(), "attention") else None
        return "attention %s -> %s" % (a0, a1), a1 is not None and a1 >= (a0 or 0) + 1
    st.run("C.5", "combat tab: \u041a\u043e\u043d\u0435\u0446 \u0446\u0438\u043a\u043b\u0430", "narrative.md: attention +1 + level // 3 (level 1 -> +1)", cycle)

    def level_up():
        editor_sheet(kit, xp_add=1000)
        xp = kit.win.blocks["experience_strip"] if "experience_strip" in kit.win.blocks else None
        if xp is None:
            return "no experience strip", False
        kit.win.answer = True
        dlg = xp.level_up()
        if dlg is None:
            return "level up not offered (%s)" % kit.session.view("training")["experience"], False
        dlg.roll.setValue(4)
        dlg.accept()
        pump()
        ch = kit.char()
        return "level %s, HP rolls %s, training %s" % (ch.level, ch.hp_rolls, ch.training), ch.level == 2
    st.run("C.6", "editor: XP; experience strip: \u041f\u043e\u0432\u044b\u0441\u0438\u0442\u044c \u0443\u0440\u043e\u0432\u0435\u043d\u044c, roll 4",
           "progression.md: level 2, the HP roll 4 added, training gained", level_up)

    def prof():
        editor_sheet(kit, training=kit.char().training + 300)
        from wp.ui.purchase_dialog import open_purchase
        dlg = open_purchase(kit.win, "buy_professionalism")
        if dlg is None:
            return "no dialog", False
        ok = dlg.save()
        pump()
        return "bought %s; %s" % (ok, dlg.message.text()), ok
    def meta2():
        sp = kit.tab("spells")
        idx = next(i for i, r in enumerate(sp.rows) if r[0] == "daze")
        sp.select(idx)
        pump()
        menu = sp.act("metamagic")
        acts = menu.actions() if menu is not None else []
        m0 = res(kit, "mana")["current"]
        if acts:
            acts[-1].trigger()
            pump()
        m1 = res(kit, "mana")["current"]
        return "level %s; menu %s; mana %s -> %s; %s" % (kit.char().level, [a.text() for a in acts], m0, m1,
                                                         kit.last_message()[:80]), m0 - m1 == 2
    st.run("C.6b", "Spells tab (level 2): Daze > Metamagic > Extend", "spells.md: cantrip +1 circle = 2 mana", meta2)
    st.run("C.7", "Training tab: \u041f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u043e\u043d\u0430\u043b\u0438\u0437\u043c, \u041a\u0443\u043f\u0438\u0442\u044c", "training.md: the professionalism of the class +1", prof)


# ------------------------------------------------------------------ d) the catalog
def part_d(kit, st, kit2):
    def search():
        cat = kit.catalog()
        cat.search.setText(u"\u042f\u0440\u043e\u0441\u0442\u044c")
        pump()
        n = sum(1 for r in cat.rows if r is not None)
        cat.search.setText("")
        pump()
        return "rows found %d" % n, n > 0
    st.run("D.1", "Catalog window: search \u00ab\u042f\u0440\u043e\u0441\u0442\u044c\u00bb", "catalog.md: the rows with the text", search)

    def take_each():
        out = []
        for kind, eid, key in (("items", None, "add"), ("weapons", None, "add"), ("armor_shields", None, "add"),
                               ("statuses", "haste", "add"), ("feats", "still_spell", "add"),
                               ("skills", None, "add")):
            cat = kit.catalog()
            from wp.app import ui_data
            kinds = ui_data.catalog_kinds()
            if kind not in kinds:
                out.append((kind, "no tab"))
                continue
            cat.show_packs(False)
            cat.types.setCurrentIndex(kinds.index(kind) + 1)
            cat.search.setText("")
            pump()
            idx = next((i for i, r in enumerate(cat.rows) if r is not None and r.kind == kind
                        and (eid is None or r.id == eid)), None)
            if idx is None:
                out.append((kind, "empty"))
                continue
            cat.select(idx)
            pump()
            kit.editor(True)
            n0 = len(kit.char().log)
            kit.win.answer = True
            kit.win.answer_text = u"\u043a\u0443\u043b\u0438\u043d\u0430\u0440\u0438\u044f"
            kit.press(cat, key)
            out.append((kind, len(kit.char().log) > n0))
            kit.editor(False)
        return str(out), all(x[1] is True for x in out)
    st.run("D.2", "Catalog: \u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c one entry of each kind (items, weapons, armor, statuses, feats, skills)",
           "catalog.md: each kind goes to the sheet (journal line)", take_each)

    def transfer():
        cat = kit.catalog()
        kit.cat_select(cat, "items", "")
        idx = next(i for i, r in enumerate(cat.rows) if r is not None and r.kind == "items")
        cat.select(idx)
        pump()
        code = cat.act("copy_code")
        cat2 = kit2.catalog()
        kit2.editor(True)
        kit2.win.answer_text = code
        r = cat2.act("paste_code")
        ok = r is not None and r.ok
        return "code %s...; imported %s" % (str(code)[:12], ok), bool(code) and ok
    st.run("D.3", "Catalog: \u041a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u0442\u044c \u043a\u043e\u0434 (character 1); \u0412\u0441\u0442\u0430\u0432\u0438\u0442\u044c \u043a\u043e\u0434... (character 2)",
           "gear.md \u00abItem codes / sharing\u00bb: the entry arrives as a new user entry", transfer)

    def mechanics():
        kit.editor(True)
        ok1, _ = cat_take(kit, "mechanics", "ranniag")
        m1 = kit.char().mechanics.mid
        ok2, _ = cat_take(kit, "mechanics", "classic")
        m2 = kit.char().mechanics.mid
        kit.editor(False)
        return "%s -> %s" % (m1, m2), m1 == "ranniag" and m2 == "classic"
    st.run("D.4", "Catalog > \u041c\u0435\u0445\u0430\u043d\u0438\u043a\u0438 (editor mode): Ranniag, then Classic",
           "modules.md: the rule set switches (warned, not blocked)", mechanics)


def run_all():
    st = Steps()
    kit = k.Kit("62a")
    try:
        part_a(kit, st)
    finally:
        kit.close()
    kit = k.Kit("62b")
    kit2 = k.Kit("62d")
    try:
        part_b(kit, st)
        part_c(kit, st)
        klementin(kit2)
        part_d(kit, st, kit2)
        bad = k.ru_problems(k.widget_texts(kit.win))
        box = kit.tab("spells").school
        schools = {box.itemData(i) for i in range(1, box.count())}
        kit.tab("combat")
        spell_words = [b for b in bad if b[len("latin: "):] in schools]    # Q445: the school words of the spells
        rest = [b for b in bad if b not in spell_words]
        st.rec("R.1", "the main window texts in Russian", "no raw key, no English outside the spells (the spell "
               "school filter shows the school words of the spells: Q445)",
               "; ".join(rest) or "ok (spell school words: %s)" % ", ".join(b[7:] for b in spell_words), not rest)
        kit.shot("62_main")
    finally:
        kit2.close()
        kit.close()
    return st.rows
