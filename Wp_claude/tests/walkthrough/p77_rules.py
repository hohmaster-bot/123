"""Package 77 B: the rules the story does not meet, played through the window on a prepared character (the sheet editor sets the numbers):
the prices of the training, the attention, two weapons, a stance, crit and iteration, charges of every kind, the reminders, own counters, the
attacks / maneuvers / resources of the editor, the sources, the rule set. The expected numbers are counted by hand from RULES/*.md.
Run: python Wp_claude/tests/walkthrough/p77_rules.py [last step]; P77_JSON = the file of the coverage."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from p77_kit import Player, export, pump  # noqa: E402
import p77_story as st  # noqa: E402
from p77_story import attack, bar_buy, fill, item, number, par, res, save, sheet, window_buy  # noqa: E402

PLAY = []


def step(sid, title):
    def wrap(fn):
        PLAY.append((sid, title, fn))
        return fn
    return wrap


def spent(p, *a, **kw):
    """The price the row showed and the training that is gone."""
    was = p.ch.training
    return bar_buy(p, *a, **kw), was - p.ch.training


@step("30", "a prepared character: the sheet editor costs nothing")
def s30(p):
    p.answer(yes=True, text=HERO)
    p.menu("new_character")
    p.editor(True)
    for kind, name in (("mechanics", "classic"), ("classes", "koldun")):
        p.click(st.find(p, kind, name).buttons["add"])
    sheet(p, ability__str__base=16, ability__dex__base=16, ability__con__base=14, ability__int__base=12, ability__wis__base=10, ability__cha__base=8,
          level=5, training=20000, attention=20)
    p.check("the editor: the numbers are set, no training is spent", (5, 20000, 20), (p.ch.level, p.ch.training, p.ch.attention))
    p.editor(False)
    st.rest_long(p)
    p.check("a long rest: spirit (5 - 1) x 5, HP 6 + 2 and 4 levels", 20, res(p, "spirit")[0])


@step("31", "every purchase of the row: the price by RULES/training.md and weapons.md")
def s31(p):
    p.check("Dex 16 -> 17: 150 x 3 (training.md)", (450, 450), spent(p, "buy_ability", "dex"))
    p.check("Dex 17 -> 18: 150 x 4", (600, 600), spent(p, "buy_ability", "dex"))
    p.check("Cha 8 -> 9: 150 x max(1, -1)", (150, 150), spent(p, "buy_ability", "cha"))
    p.check("a reaction: 200 x 2", (400, 400), spent(p, "buy_reaction"))
    p.check("one more: 200 x 3", (600, 600), spent(p, "buy_reaction"))
    p.check("a shield grade: 100", (100, 100), spent(p, "buy_shield_grade"))
    p.check("a seed: 200", (200, 200), spent(p, "buy_seed", text=SEED))
    p.check("the seed sprouts: 200", (200, 200), spent(p, "sprout_seed"))
    p.check("... it has sprouted (the quirk itself comes in the story: training.md)", True, p.ch.seeds[0].sprouted)
    p.check("a language, 1 project: 30 x 1", (30, 30), spent(p, "buy_language", text=TONGUE))
    p.check("the first native language is free", (0, 0), spent(p, "make_language_native", p.ch.languages[0].lid))
    p.check("one more language: 30", (30, 30), spent(p, "buy_language", text=TONGUE + " 2"))
    p.check("the second native one, Int +1 = 1 native already: 100", (100, 100), spent(p, "make_language_native", p.ch.languages[1].lid))
    p.check("unarmed combat +1 grade: (30 + 5 x 0) x 1 x 1 (weapons.md)", (30, 30), spent(p, "buy_weapon_grade", "unarmed_combat"))
    p.check("the group Contact +1 grade: 30 x 1 x scale 3", (90, 90), spent(p, "buy_weapon_grade", "contact"))
    p.check("combat basics of a scale 1 branch: 50", (50, 50), spent(p, "buy_combat_basics", "unarmed_combat"))
    p.check("... once only", "refused", bar_buy(p, "buy_combat_basics", "unarmed_combat")[0])
    p.check("the attention course +1: 200", (200, 200), spent(p, "buy_attention_course"))


def attention(p, pid):
    """One attention paid in its window; -> (attention spent, what is asked)."""
    was = p.ch.attention
    p.click(p.tab("training").structured.buttons[pid])
    p.click(p.win.form_dialog.save_button, force=True)
    return was - p.ch.attention


@step("32", "the attention buys")
def s32(p):
    was = p.ch.training
    p.check("training for 1 attention: comfort (Dex 4 + course 1) / 2 = 2.5 x (5 + 5 x 5)", (1, 75), (attention(p, "attention_to_training"), p.ch.training - was))
    p.check("points of the base: 0.2 x (Int 1 + course 1) = 0.4", (1, 4), (attention(p, "attention_to_base_points"), p.ch.base_points_tenths))
    p.check("OV: Con 2 + course 1", (1, 3), (attention(p, "convert_attention"), p.ch.ov))
    sheet(p, trauma=20)
    p.editor(False)
    page = p.tab("injuries")
    p.choose(page.severity, value="medium")
    p.click(page.buttons["take"])
    p.check("a medium injury takes 5 OT: 20 - 5", 15, p.ch.trauma)
    p.check("OT for 1 attention: max(2, Str 3) + course 1 = 4", (1, 11), (attention(p, "remove_ot_attention"), p.ch.trauma))
    rl = p.ch.injuries[0].heal_rating
    p.check("the healing rating for 1 attention: + max(2, Str 3) + course 1", (1, rl + 4), (attention(p, "raise_heal_rating"), p.ch.injuries[0].heal_rating))


def take(p, kind, name):
    """The catalog: a row, Add."""
    cat = st.find(p, kind, name)
    p.click(cat.buttons["add"])


def hits(p, name):
    """The numbers of the rows of the attack list whose name starts like this."""
    return [number(w["button"].text()) for w in p.win.blocks["combat"].attack_list.widgets.values()
            if "button" in w and w["button"].text().startswith(name)]


@step("33", "two weapons, the off hand, the hands")
def s33(p):
    p.editor(True)
    take(p, "weapons", st.DAGGER)
    take(p, "weapons", st.DAGGER)
    p.editor(False)
    for i in [x.iid for x in p.ch.items if x.name == st.DAGGER]:
        page = p.tab("inventory")
        p.row(page.table, next(r for r, x in enumerate(page.rows) if x[0] == i))
        p.click(page.buttons["hands"])
    p.check("two daggers in the hands: BAB 0 + Str 3 each", [3, 3], hits(p, st.DAGGER))
    p.click(attack(p, st.DAGGER)["twf"])
    p.check("two weapons without the feat, a light one in the off hand: 3 - 4, 3 - 8; the other one alone 3 (combat.md)", [-1, -5, 3], hits(p, st.DAGGER))
    p.click(attack(p, st.DAGGER)["twf"])
    p.check("... switched off", [3, 3], hits(p, st.DAGGER))
    page = p.tab("doll")
    was = (page.held["left_hand"], page.held["right_hand"])
    p.popup(page.click("left_hand"), text=p.win.tr("gear.menu.other_hand"), area="doll")
    page = p.tab("doll")
    p.check("into the other hand: the two daggers change places", was[::-1], (page.held["left_hand"], page.held["right_hand"]))


@step("34", "a stance, a condition by hand, an item switched on, a metamagic")
def s34(p):
    p.editor(True)
    take(p, "feats", "me_liquescit")
    take(p, "feats", "empower_spell")
    take(p, "items", "ring_of_guard")
    take(p, "race_abilities", "banner_of_blood")
    p.editor(False)
    row = p.win.blocks["combat"].defense_row
    p.choose(row.stance, index=1)
    p.check("the stance is on", True, bool(p.ch.active_stance))
    p.choose(row.stance, index=0)
    p.check("... and off", True, not p.ch.active_stance)
    page = p.tab("feats")
    p.click(next(iter(page.condition_boxes.values())))
    p.check("the condition 'on horseback' is on (the DR 2 of the race ability works only then)", 1, len(p.ch.manual_conditions))
    ring = next(i for i in p.ch.items if i.wkind == "ring_of_guard" or "\u0437\u0430\u0449\u0438\u0442\u044b" in i.name)
    page = p.tab("inventory")
    p.row(page.table, next(r for r, x in enumerate(page.rows) if x[0] == ring.iid))
    p.answer(yes=True)
    was = res(p, "spirit")[0]
    p.click(page.buttons["activate"])
    p.check("the ring is switched on for its price of the day: 1 spirit", (True, was - ring.activation_day), (bool(item(p, ring.name).activated), res(p, "spirit")[0]))
    page = p.tab("inventory")
    p.row(page.table, next(r for r, x in enumerate(page.rows) if x[0] == ring.iid))
    p.click(page.buttons["activate"])
    p.check("... and off", False, bool(item(p, ring.name).activated))


@step("35", "own counters; the numbers of the account")
def s35(p):
    b = p.win.blocks["resources"]
    acc = b.account
    for name, n, most in (("\u0421\u0442\u0440\u0435\u043b\u044b", 5, "9"), ("\u0414\u043d\u0438", 1, "")):
        p.click(acc.add)
        d = b.dialog
        p.type(d.name, name)
        p.type(d.value, str(n))
        p.type(d.most, most)
        p.click(st.ok_of(d), force=True)
    p.check("two counters", 2, len(p.ch.counters))
    cid = p.ch.counters[0].cid
    p.click(acc.counters[cid]["plus"])
    p.check("5 + 1", 6, p.ch.counters[0].value)
    acts = acc.open_menu(cid)
    p.popup(acc.menu, act=acts["down"], area="resources")
    p.check("moved down", cid, p.ch.counters[1].cid)
    acts = acc.open_menu(cid)
    p.popup(acc.menu, act=acts["edit"], area="resources")
    p.type(b.dialog.value, "3")
    p.click(st.ok_of(b.dialog), force=True)
    p.check("the counter is edited", 3, p.ch.counters[1].value)
    acts = acc.open_menu(cid)
    p.popup(acc.menu, act=acts["delete"], area="resources")
    p.check("one counter is left", 1, len(p.ch.counters))


@step("36", "the window of the resources, attacks and maneuvers")
def s36(p):
    p.editor(True)
    p.menu("records_editor")
    d = p.win.records_dialog
    for kind in ("pools", "attacks", "maneuvers"):
        p.choose(d.kind, value=kind)
        n = len(d.ids)
        p.click(d.buttons["add"], force=True)
        if kind == "maneuvers":       # package 83 C4: the window of a special attack, and it asks for a name
            from PySide6.QtWidgets import QDialogButtonBox
            sp = p.win.special_dialog
            p.type(sp.name, "Own 77")
            box = sp.findChild(QDialogButtonBox)
            p.click(box.button(QDialogButtonBox.Ok) or box.button(QDialogButtonBox.Save), force=True)
        else:
            p.click(p.win.form_dialog.save_button, force=True)
        d.reload()
        p.check("%s: a new one" % kind, n + 1, len(d.ids))
        p.row(d.list, len(d.ids) - 1)
        p.click(d.buttons["remove"], force=True)
        p.check("%s: it is gone" % kind, n, len(d.ids))
    d.close()
    p.editor(False)


@step("37", "the sources of a number, a rule number")
def s37(p):
    from wp.ui import sources_dialog
    p.editor(True)
    was = par(p, "fort")
    d = sources_dialog.open_sources(p.win, "fort")
    p.type(d.new_name, "\u041c\u0430\u0441\u0442\u0435\u0440")
    p.type(d.new_value, "2")
    p.click(d.add_button, force=True)
    p.check("an own source: Fortitude + 2", number(was) + 2, number(par(p, "fort")))
    sid = p.ch.source_rows[-1].sid
    d.set_value(sid, 3)
    p.check("... + 3", number(was) + 3, number(par(p, "fort")))
    d.toggle(sid, False)
    p.check("... switched off", number(was), number(par(p, "fort")))
    d.remove(sid)
    d.close()
    from wp.ui.rules_dialog import open_rules
    p.use("window:PageWindow:settings/SettingsPage.buttons.rules", lambda: open_rules(p.win))
    d = p.win.rules_dialog
    p.row(d.table, 0)
    was = d.rows[0][2]
    p.type(d.value, "7")
    p.click(d.set_button, force=True)
    p.check("a rule number is 7 for this character", (7, True), (d.rows[0][2], d.rows[0][4]))
    p.click(d.reset_button, force=True)
    p.check("... back to the shipped one", (was, False), (d.rows[0][2], d.rows[0][4]))
    d.close()
    p.editor(False)


@step("38", "the reminders with a button")
def s38(p):
    p.editor(True)
    take(p, "class_abilities", "volsh_avatar_2")
    take(p, "race_abilities", "unkillable_monster")
    p.editor(False)
    cb = p.win.blocks["combat"]
    p.click(cb.buttons["combat"])
    p.click(cb.buttons["combat"])
    r = p.win.blocks["reminders"]
    p.check("the end of a fight: the reminder of the ability", 1, len(r.trigger_rows))
    p.click(r.trigger_rows[list(r.trigger_rows)[0]]["delete"], force=True)
    p.check("... deleted", 0, len(r.trigger_rows))
    p.answer(choice="dying")
    n = len([x for x in p.ch.statuses if x.active])
    st.hit(p, res(p, "hp")[0] + 1)
    for nid in list(r.trigger_rows):
        w = r.trigger_rows[nid]
        if "action" in w:
            p.click(w["action"], force=True)
            p.check("the button of the reminder puts the status on", n + 1, len([x for x in p.ch.statuses if x.active]))
    for nid in list(r.trigger_rows)[:1]:
        p.click(r.trigger_rows[nid]["handled"], force=True)
    st.heal(p, 60)
    st.rest_long(p)


@step("39", "Ranniag: the energy; the quirk is burnt; the monthly things")
def s39(p):
    p.answer(yes=True)
    p.editor(True)
    take(p, "mechanics", "ranniag")
    take(p, "armor_shields", st.LEATHER)
    p.editor(False)
    st.do(p, "inventory", st.LEATHER, "equip")
    p.click(p.win.blocks["combat"].buttons["zero"])
    fight = p.win.blocks["combat"].buttons["combat"]
    most, bp = res(p, "balance")[1], p.ch.bp_current
    p.click(fight)
    st.hit(p, 1)
    st.hit(p, 1)
    p.click(fight)
    p.check("two hits in a fight: the energy maximum is 2 less and stays so after the fight", (2, most - 2), (p.ch.energy_lost, res(p, "balance")[1]))
    p.click(p.win.blocks["resources"].rows["balance"].button_widgets["restore_energy"], force=True)
    p.check("1 BP gives the energy back; the spent BP is part of the maximum", (0, bp - 1, most - 1), (p.ch.energy_lost, p.ch.bp_current, res(p, "balance")[1]))
    n = p.tab("narrative")
    p.choose(n.kind, value="quirk")
    p.type(n.name_edit, SEED)
    p.click(n.buttons["add"])
    p.row(n.table, 0)
    p.click(n.buttons["close"])
    p.check("the quirk is burnt", True, p.ch.quirks[0].burned)


HERO, TONGUE = "\u0420\u0430\u0442\u043d\u0438\u043a", "\u0413\u043d\u043e\u043c\u0438\u0439"
SEED = "\u0417\u0435\u0440\u043d\u043e 77"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    last = sys.argv[1] if len(sys.argv) > 1 else ""
    p = Player("rules")
    for sid, title, fn in PLAY:
        p.step = sid
        try:
            fn(p)
        except Exception as e:  # noqa: BLE001 - a finding; the next step goes on
            import traceback
            Player.errors.append((sid, title, "%r %s" % (e, traceback.format_exc()[-700:])))
        if sid == last:
            break
    for r in Player.rows:
        print("%s %s | %s | expected %s | shown %s" % ("ok  " if r[4] else "DIFF", r[0], r[1], r[2], r[3]))
    for e in Player.errors:
        print("ERROR", *e)
    print("numbers %d, differ %d; errors %d" % (len(Player.rows), sum(not r[4] for r in Player.rows), len(Player.errors)))
    if os.environ.get("P77_JSON"):
        export(os.environ["P77_JSON"])


if __name__ == "__main__":
    main()
