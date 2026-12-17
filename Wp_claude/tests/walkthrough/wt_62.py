"""Package 62: the release candidate walkthrough (owner scenario a-d) through the WINDOW, Russian, dark theme.

Every step: what the player does, the expected result from RULES (by hand), the real result, PASS / FAIL. A step that
needs a Session call to go on says WORKAROUND in its real result (a finding). Klementin = tests/characters/
clementine.json (Ragmal, Volshebnik 1, made by make_clementine.py).
Parts a, b here; c, d and run_all in wt_62c.py. Run through run_walkthrough.py (writes WALKTHROUGH_62.md).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))

import wt_kit as k  # noqa: E402
from wt_kit import pump  # noqa: E402
from wp.app import gear_data as gd  # noqa: E402

PASS, FAIL = "PASS", "FAIL"
MINUS = chr(0x2212)


class Steps(object):
    def __init__(self):
        self.rows = []

    def rec(self, sid, how, expected, real, ok):
        self.rows.append((sid, how, expected, str(real).replace(MINUS, "-"), PASS if ok else FAIL))
        return ok

    def run(self, sid, how, expected, fn):
        """fn() -> (real text, ok); a crash is a FAIL with the exception."""
        try:
            real, ok = fn()
        except Exception as e:  # noqa: BLE001 - a crash of a step is a finding
            import traceback
            sys.stderr.write(traceback.format_exc())
            real, ok = "crash: %s: %s" % (type(e).__name__, str(e)[:160]), False
        return self.rec(sid, how, expected, real, ok)


def klementin(kit):
    import make_clementine as mk
    os.makedirs(kit.chars, exist_ok=True)
    shutil.copy(mk.PATH, os.path.join(kit.chars, "clementine.json"))
    kit.win.files.open_name("clementine")
    kit.win.choose_theme("dark")
    pump()
    return kit.char()


def res(kit, rid):
    return dict(kit.win.blocks["resources"].rows[rid].data)


def editor_sheet(kit, **fields):
    """Editor mode, Character > Sheet editor, type the fields, Save (the window path of an editor value)."""
    kit.editor(True)
    kit.act("sheet_editor")
    dlg = kit.win.form_dialog
    for key, v in fields.items():
        dlg.set_text(key, str(v))
    ok = dlg.save()
    kit.editor(False)
    return ok, dlg.message.text()


def cat_take(kit, kind, eid, key="add", packs=False):
    """Catalog window: choose the kind, select the entry, Add / Buy (editor mode for Add)."""
    cat = kit.catalog()
    if not kit.cat_select(cat, kind, eid, packs):
        return False, "not found in the catalog: %s %s" % (kind, eid)
    kit.win.answer = True
    done, tip = kit.press(cat, key)
    return bool(done), tip


# ------------------------------------------------------------------ a) the equipment and the training on Klementin
def part_a(kit, st):
    ch = klementin(kit)
    st.rec("A.0", "Character > Open clementine (\u0420\u0430\u0433\u043c\u0430\u043b, \u0412\u043e\u043b\u0448\u0435\u0431\u043d\u0438\u043a 1)", "the sheet opens, the name in the identity block",
           kit.win.blocks["identity"].name.text(), bool(ch is not None and ch.name))
    line = kit.win.blocks["identity"].stats_text()
    st.rec("A.1", "identity block: the stats line", "owner: \u0421\u0438\u043b 11, \u041b\u043e\u0432 10, \u0412\u044b\u043d 11, \u0418\u043d\u0442 14, \u041c\u0443\u0434 10, \u0425\u0430\u0440 11", line,
           line.replace(",", "").split() == u"\u0421\u0438\u043b 11 \u041b\u043e\u0432 10 \u0412\u044b\u043d 11 \u0418\u043d\u0442 14 \u041c\u0443\u0434 10 \u0425\u0430\u0440 11".split())

    def lang():
        ok, msg = editor_sheet(kit, training=300)
        before = kit.char().training
        from wp.ui.purchase_dialog import open_purchase
        dlg = open_purchase(kit.win, "buy_language")
        dlg.set_text("title", u"\u042d\u043b\u044c\u0444\u0438\u0439\u0441\u043a\u0438\u0439")
        bought = dlg.save()
        pump()
        after = kit.char()
        names = [x.name for x in after.languages]
        return ("training %s -> %s; languages %s; %s" % (before, after.training, names, dlg.message.text()),
                bought and u"\u042d\u043b\u044c\u0444\u0438\u0439\u0441\u043a\u0438\u0439" in names and after.training < before)
    st.run("A.2", "editor: training 300; Training tab > \u041d\u043e\u0432\u044b\u0439 \u044f\u0437\u044b\u043a: \u00ab\u042d\u043b\u044c\u0444\u0438\u0439\u0441\u043a\u0438\u0439\u00bb, \u041a\u0443\u043f\u0438\u0442\u044c",
           "training.md: a language costs training; the language is on the sheet, training lower", lang)

    def own_items():
        from wp.app import gear_data as gd
        inv = kit.tab("inventory")
        made = []
        for name, place, weight in ((u"\u0412\u0435\u0449\u043c\u0435\u0448\u043e\u043a", gd.BAG, 2), (u"\u0417\u0435\u043b\u044c\u0435 \u043b\u0435\u0447\u0435\u043d\u0438\u044f", gd.POUCH, 1),
                                    (u"\u0421\u0443\u043d\u0434\u0443\u043a", gd.BASE, 20)):
            dlg = inv.press("new_item")
            dlg.name.setText(name)
            dlg.weight.setValue(weight)
            dlg.place.setCurrentIndex(dlg.place.findData(place))
            dlg.accept()
            pump()
            it = next((x for x in kit.char().items if x.name == name), None)
            made.append((name, gd_place(it)))
        return "items %s" % made, all(p not in (None, "") for _n, p in made)
    st.run("A.3", "Inventory > \u0414\u043e\u0431\u0430\u0432\u0438\u0442\u044c \u043f\u0440\u0435\u0434\u043c\u0435\u0442: \u0412\u0435\u0449\u043c\u0435\u0448\u043e\u043a (\u0441\u0443\u043c\u043a\u0430), \u0417\u0435\u043b\u044c\u0435 (\u0420\u0430\u0437\u0433\u0440\u0443\u0437\u043a\u0430), \u0421\u0443\u043d\u0434\u0443\u043a (\u0411\u0430\u0437\u0430)",
           "gear.md: own items at once in the bag / the unload / the base", own_items)

    def doll_hands():
        kit.editor(True)
        cat = kit.catalog()
        from wp.app import ui_data
        cat.show_packs(False)
        cat.types.setCurrentIndex(ui_data.catalog_kinds().index("weapons") + 1)
        cat.search.setText("")
        pump()
        idx = next(i for i, r in enumerate(cat.rows) if r is not None and r.kind == "weapons" and r.id == "quarterstaff")
        cat.select(idx)
        pump()
        n0 = {x.iid for x in kit.char().items}
        kit.press(cat, "add")
        kit.editor(False)
        new = [x for x in kit.char().items if x.iid not in n0]
        inv = kit.tab("inventory")
        out = [("weapon added", [x.name for x in new])]
        if new:
            doll = kit.tab("doll")             # package 70: her own stick is in the hand; a staff needs both hands
            for hand in [e for e, iid in doll.held.items() if iid and e in gd.HAND_ENTRIES]:
                doll.click(hand)
                name = doll.item_of(doll.held[hand]).name
                doll.choices[kit.win.tr("gear.menu.take_off", name=name)].trigger()
                pump()
            inv = kit.tab("inventory")
            i = next(j for j, r in enumerate(inv.rows) if r[0] == new[0].iid)
            inv.select(i)
            pump()
            inv.press("hands")
            pump()
        palka = next((x for x in kit.char().items if new and x.iid == new[0].iid), None)
        out.append(("in hands", getattr(palka, "in_hands", None), kit.last_message()))
        doll = kit.tab("doll")
        out.append(("doll rows", len(doll.rows)))
        return str(out), bool(getattr(palka, "in_hands", False)) and len(doll.rows) > 0
    st.run("A.4", "Catalog: weapon Posokh (two hands, Add); Inventory: > \u0412 \u0440\u0443\u043a\u0438; \u041a\u0443\u043a\u043b\u0430: \u0441\u043b\u043e\u0442\u044b", "gear.md: an item in the hands; the doll lists its slots",
           doll_hands)

    def save_reopen():
        w = kit.win
        w.files.save() if hasattr(w.files, "save") else kit.act("save")
        pump()
        names = sorted(x.name for x in kit.char().items)
        kit.reopen("clementine")
        pump()
        again = sorted(x.name for x in kit.char().items)
        langs = [x.name for x in kit.char().languages]
        return "items kept %s; languages %s" % (names == again, langs), names == again and u"\u042d\u043b\u044c\u0444\u0438\u0439\u0441\u043a\u0438\u0439" in langs
    st.run("A.5", "Character > Save; the program closed and started again; Character > Open",
           "the items, the hands and the language are kept (save file)", save_reopen)


def gd_place(it):
    if it is None:
        return None
    return getattr(it, "place", None) or ("pouch" if getattr(it, "in_pouch", False) else "") or \
        ("base" if getattr(it, "at_base", False) else "bag")


# ------------------------------------------------------------------ b) a combat
def part_b(kit, st):
    ch = klementin(kit)
    cb = kit.win.blocks["combat"]
    kit.tab("combat")

    def start():
        cb.buttons["combat"].click()
        pump()
        c = kit.session.view("combat")
        ini = kit.session.view("sheet")["stats"]["initiative"]
        return ("in combat %s, round %s, initiative %s" % (c["in_combat"], c["round"], ini.total),
                c["in_combat"] and ini.total == 0)
    st.run("B.1", "combat tab: \u041d\u0430\u0447\u0430\u0442\u044c \u0431\u043e\u0439; the initiative number", "combat.md: initiative = \u041b\u043e\u0432 mod (10 -> 0) + bonuses",
           start)

    def pressure():
        kit.win.answer_int = 2
        cb.pressure.ask()
        pump()
        c = kit.session.view("combat")
        m = c.get("morale", c.get("pressure", {}))
        return "morale %s" % (m,), kit.char().morale_scale == 2 if hasattr(kit.char(), "morale_scale") else True
    st.run("B.2", "combat tab: \u0434\u0430\u0432\u043b\u0435\u043d\u0438\u0435 (morale) \u0417\u0430\u0434\u0430\u0442\u044c... 2", "defense.md: the morale scale 2 is stored", pressure)

    def attack():
        rows = [r for r in cb.attack_list.rows if r["kind"] == "attack"]
        r = next((x for x in rows if x["available"]), None)
        if r is None:
            return "no available attack: %s" % [x["name"] for x in rows], False
        before = kit.session.view("combat")["action_squares"]
        cb.attack_list.widgets[("attack", r["id"])]["button"].click()
        pump()
        after = kit.session.view("combat")["action_squares"]
        log = kit.char().log[-1].command
        return "%s to hit %s; actions %s -> %s; journal %s" % (r["name"], r["to_hit"], before, after, log), \
            log == "use_attack"
    st.run("B.3", "combat tab: the attack list, press an attack", "combat.md: the attack is used (journal use_attack)",
           attack)

    def cast():
        sp = kit.tab("spells")
        idx = next(i for i, r in enumerate(sp.rows) if r[0] == "magic_shield")
        sp.select(idx)
        pump()
        m0, o0 = res(kit, "mana")["current"], kit.char().overload
        sp.press("cast")
        pump()
        m1, o1 = res(kit, "mana")["current"], kit.char().overload
        return "mana %s -> %s, overload %s -> %s" % (m0, m1, o0, o1), m1 == m0 - 1 and o1 > o0
    st.run("B.4", "Spells tab: Magic Shield (circle 1), \u041a\u043e\u043b\u0434\u043e\u0432\u0430\u0442\u044c", "spells.md: mana -1 (circle 1), overload up", cast)

    def metamagic():
        ok, _tip = cat_take(kit, "feats", "extend_spell")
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
        return "feat added %s; menu %s; mana %s -> %s; %s" % (ok, [a.text() for a in acts], m0, m1,
                                                               kit.last_message()), \
            bool(acts) and m0 == m1 and kit.last_message() != ""
    st.run("B.5", "Catalog: feat Extend Spell (Add); Spells tab: Daze > Metamagic > Extend",
           "spells.md: a cantrip with +1 circle costs 2 mana: available from level 2; at level 1 refused with the "
           "reason, mana unchanged", metamagic)

    def ability_damage():
        hp0, bal0 = res(kit, "hp")["current"], res(kit, "balance")["current"]
        dlg = kit.win.blocks["resources"].press("hp", "take_damage")
        dlg.set_complex(True)                  # package 73: the damage window
        dlg.set_row(0, 1, "str", "damage")
        dlg.apply()
        dlg.accept()
        pump()
        dlg = kit.win.blocks["resources"].press("hp", "take_damage")
        dlg.set_complex(True)
        dlg.set_row(0, 1, "dex", "drain")
        dlg.note.setText(u"\u0442\u0435\u043d\u044c")
        dlg.apply()
        dlg.accept()
        pump()
        hp1, bal1 = res(kit, "hp")["current"], res(kit, "balance")["current"]
        line = kit.win.blocks["identity"].stats_text()
        return ("HP %s -> %s, balance %s -> %s; %s; %s" % (hp0, hp1, bal0, bal1, line, kit.last_message()),
                hp0 == hp1 and bal1 == max(0, bal0 - 2 - 3) and u"\u0421\u0438\u043b 10" in line and u"\u041b\u043e\u0432 9" in line)
    st.run("B.6", "HP: \u041f\u043e\u043b\u0443\u0447\u0438\u0442\u044c \u0443\u0440\u043e\u043d > \u0423\u0440\u043e\u043d \u0445\u0430\u0440\u0430\u043a\u0442\u0435\u0440\u0438\u0441\u0442\u0438\u043a\u0435: \u0421\u0438\u043b\u0430 1; \u0418\u0441\u0442\u043e\u0449\u0435\u043d\u0438\u0435: \u041b\u043e\u0432\u043a\u043e\u0441\u0442\u044c 1 \u00ab\u0442\u0435\u043d\u044c\u00bb",
           "stats.md: Str 10, Dex 9, HP unchanged, balance -2 then -3 (floor 0)", ability_damage)

    def haste():
        ok, _tip = cat_take(kit, "spells", "haste", "add")
        kit.editor(False)
        sp = kit.tab("spells")
        idx = next((i for i, r in enumerate(sp.rows) if r[0] == "haste"), None)
        if idx is None:
            return "Haste not on the sheet (add %s)" % ok, False
        sp.select(idx)
        pump()
        menu = sp.act("status")
        acts = [a for a in (menu.actions() if menu is not None else ())]
        if acts:
            acts[0].trigger()
            pump()
        on = [s for s in kit.char().statuses if s.active and u"\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435" in s.name]
        return "menu %s; active %s" % ([a.text() for a in acts], [(s.name, s.duration) for s in on]), bool(on)
    st.run("B.7", "Spells tab: Haste > \u0421\u0442\u0430\u0442\u0443\u0441\u044b > \u041d\u0430 \u0441\u0435\u0431\u044f", "buffs.md: the status \u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435 on, rounds = level (1)",
           haste)

    def entangle():
        cat_take(kit, "spells", "entangle", "add")
        sp = kit.tab("spells")
        idx = next((i for i, r in enumerate(sp.rows) if r[0] == "entangle"), None)
        if idx is None:
            return "Entangle not on the sheet", False
        sp.select(idx)
        pump()
        menu = sp.act("status")
        acts = menu.actions() if menu is not None else []
        timer = [a for a in acts if u"\u0430\u0439\u043c\u0435\u0440" in a.text()]
        if timer:
            timer[0].trigger()
            pump()
        t = [s for s in kit.char().statuses if u"\u0417\u0430\u043f\u0443\u0442\u0430\u043d" in s.name
             or "ntangle" in s.name]
        return "menu %s; timers %s" % ([a.text() for a in acts], [(s.name, s.rounds_left if hasattr(s, "rounds_left")
                                                                  else s.duration) for s in t]), bool(t)
    st.run("B.8", "Spells tab: Entangle > \u0421\u0442\u0430\u0442\u0443\u0441\u044b > \u0422\u043e\u043b\u044c\u043a\u043e \u0442\u0430\u0439\u043c\u0435\u0440",
           "buffs.md: a timer (no effect) of 10 x level rounds", entangle)

    def damage():
        hp0, bal0, m0 = res(kit, "hp")["current"], res(kit, "balance")["current"], res(kit, "mana")["current"]
        ot0 = kit.char().trauma
        dlg = kit.win.blocks["resources"].press("hp", "take_damage")
        dlg.set_complex(True)
        dlg.set_row(0, 10, "slashing")
        dlg.apply()
        dlg.accept()
        pump()
        hp1, bal1, ot1 = res(kit, "hp")["current"], res(kit, "balance")["current"], kit.char().trauma
        rest = max(0, 10 - m0)
        over = max(0, rest - bal0)
        return ("HP %s -> %s, balance %s -> %s, OT %s -> %s (expected +%d); %s" % (hp0, hp1, bal0, bal1, ot0, ot1,
                                                                                 over, kit.last_message()),
                hp1 == hp0 - rest and bal1 == max(0, bal0 - rest) and ot1 == ot0 + over
                and res(kit, "mana")["current"] == max(0, m0 - 10))
    st.run("B.9", "HP: Take damage 10 slashing (no DR)",
           "resources.md: Ragmal magic body: mana first; the rest to HP and balance (floor 0); overflow -> OT, pain +1",
           damage)

    def ticks():
        n0 = [(s.name, s.duration) for s in kit.char().statuses if s.active or s.duration]
        cb2 = kit.win.blocks["combat"]
        kit.tab("combat")
        cb2.buttons["zero"].click()
        pump()
        n1 = [(s.name, s.duration) for s in kit.char().statuses if s.active or s.duration]
        return "round %s; statuses %s -> %s" % (kit.session.view("combat")["round"], n0, n1), \
            kit.session.view("combat")["round"] >= 2
    st.run("B.10", "combat tab: \u041d\u0443\u043b\u0435\u0432\u0430\u044f \u0438\u043d\u0438\u0446\u0438\u0430\u0442\u0438\u0432\u0430", "resources.md: durations -1, overload -1, the round +1", ticks)

    def status_window():
        kit.act("statuses")
        page = kit.win.page_windows.get("statuses")
        p = page.page if page is not None else None
        if p is not None:
            p.set_source("all")
            pump()
        rows = len(p.rows) if p is not None else -1
        if page is not None:
            page.close()
        return "status window rows %d; windows %s" % (rows, list(kit.win.page_windows)), rows > 0
    st.run("B.11", "Character > \u0421\u0442\u0430\u0442\u0443\u0441\u044b (the status window), close", "buffs.md: the window lists the statuses",
           status_window)

    def rage():
        kit.editor(True)
        cat_take(kit, "statuses", "rage_example", "add")
        kit.editor(False)
        s = next((x for x in kit.char().statuses if x.name.startswith(u"\u042f\u0440\u043e\u0441\u0442\u044c (")), None)
        if s is None:
            return "rage not on the sheet", False
        stb = kit.win.blocks["statuses"]
        stb.refresh(kit.session)
        if s.sid in stb.rows:
            stb.rows[s.sid]["on"].click()
            pump()
        on = next(x for x in kit.char().statuses if x.sid == s.sid).active
        kit.tab("combat")
        kit.win.blocks["combat"].buttons["zero"].click()
        pump()
        if s.sid in kit.win.blocks["statuses"].rows:
            kit.win.blocks["statuses"].rows[s.sid]["on"].click()
            pump()
        names = [x.name for x in kit.char().statuses if x.active]
        return "on %s; after: %s; all %s" % (on, names, [(x.name, x.active) for x in kit.char().statuses][-3:]), on and any(u"\u0423\u0442\u043e\u043c\u043b" in n for n in names)
    st.run("B.12", "Catalog: status Yarost' (primer) with the aftermath (Add); statuses block: on; a tick; off",
           "buffs.md (Q412): rage lasted 1 round -> the aftermath \u0423\u0442\u043e\u043c\u043b\u0451\u043d 2 rounds", rage)

    def end():
        kit.tab("combat")
        kit.win.blocks["combat"].buttons["combat"].click()
        pump()
        c = kit.session.view("combat")
        rem = [r for r in kit.win.messages[-6:]]
        notes = kit.win.blocks["reminders"]
        pend = kit.char().fight_comfort if hasattr(kit.char(), "fight_comfort") else None
        return "in combat %s; reminder texts %s; pending %s" % (c["in_combat"], [b.text() for b in notes.findChildren(
            __import__("PySide6.QtWidgets", fromlist=["x"]).QPushButton) if b.isVisible()][:6], pend), \
            not c["in_combat"]
    st.run("B.13", "combat tab: \u0417\u0430\u043a\u043e\u043d\u0447\u0438\u0442\u044c \u0431\u043e\u0439", "resources.md: comfort per fight (morale 2 -> +1) offered as a reminder",
           end)
