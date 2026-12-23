"""Package 77 B: the game of a player from an empty program, only through the window (p77_kit.Player). Every number is counted by
hand from Wp_claude/RULES/ (the comment beside it) and compared with what the window SHOWS, never with the engine.
Run: python Wp_claude/tests/walkthrough/p77_story.py [last step]  -> the steps, the numbers, the errors."""
import faulthandler
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from p77_kit import Player, export, number, pump, ui_scan  # noqa: E402
from PySide6.QtWidgets import (QAbstractSpinBox, QCheckBox, QComboBox, QPlainTextEdit, QTableWidget)  # noqa: E402

NAME = "\u041c\u0430\u0440\u0442\u0430"
STATS = (("str", 14), ("dex", 14), ("con", 14), ("int", 16), ("wis", 10), ("cha", 12))
STORY = []
HANGS = 600                            # s: a window that waits for an answer nobody gives: where it stands is printed


def step(sid, title):
    def wrap(fn):
        STORY.append((sid, title, fn))
        return fn
    return wrap


# ------------------------------------------------------------ what the player reads
def res(p, rid):
    """(current, max) of a resource row as shown."""
    text = p.win.blocks["resources"].rows[rid].value.text().replace("\u2212", "-")
    parts = [number(x) for x in text.split("/")]
    return tuple(parts) if len(parts) > 1 else (parts[0], None)


def par(p, nid):
    return p.win.blocks["parameters"].cells[nid].value.text().replace("\u2212", "-")


def ac(p, nid):
    return p.win.blocks["ac_block"].cells[nid].value.text().replace("\u2212", "-")


def catalog(p):
    if "catalogs" not in p.win.page_windows:
        p.menu("top.catalog")
    return p.win.page_windows["catalogs"].page


def find(p, kind, name, packs=False):
    """A row of the catalog by its name: the tab of the type, the search, a click on the row."""
    cat = catalog(p)
    if packs != cat.packs_tab():
        p.use("window:PageWindow:catalogs/CatalogsPage.tabs", lambda: cat.show_packs(packs), cat.window())
    if not packs:
        p.use("window:PageWindow:catalogs/CatalogsPage.types", lambda: cat.kind.setCurrentIndex(cat.kind.findData(kind)),
              cat.window())
    p.type(cat.search, name)
    rows = [i for i, r in enumerate(cat.rows) if r is not None and name in (r.name, r.id)]
    if not rows:
        raise RuntimeError("the catalog shows no %s %r" % (kind, name))
    p.row(cat.table, rows[0])
    return cat


def fill(p, dlg, **values):
    """The fields of a form typed / chosen by the player."""
    for key, v in values.items():
        w = dlg.widgets[key]
        if isinstance(w, QCheckBox):
            if w.isChecked() != bool(v):
                p.click(w)
        elif isinstance(w, QComboBox) and not w.isEditable():
            p.choose(w, value=v)
        elif isinstance(w, (QPlainTextEdit, QAbstractSpinBox)) or hasattr(w, "text"):
            p.type(w, str(v))
        else:
            dlg.set_text(key, v)


def save(p, dlg):
    p.click(dlg.save_button, force=True)
    if dlg.message.text():
        raise RuntimeError("the form refused: " + dlg.message.text())


def sheet(p, **values):
    p.editor(True)
    p.menu("sheet_editor")
    dlg = p.win.form_dialog
    fill(p, dlg, **{k.replace("__", ":"): v for k, v in values.items()})
    save(p, dlg)


# ------------------------------------------------------------ the story
@step("1", "an empty program: a new character with a chosen look")
def s1(p):
    p.shot("p77_empty")
    p.answer(text=NAME)
    p.menu("new_character")
    p.check("name in the header", NAME, p.win.blocks["identity"].name.text())
    p.check("HP of a new character: d8 + Con 0", (8, 8), res(p, "hp"))
    p.check("training of a new character", 1000, p.ch.training)


@step("2", "the rule set, the race, the class, the stats")
def s2(p):
    p.editor(True)
    cat = find(p, "mechanics", "classic")
    p.answer(yes=True)
    p.click(cat.buttons["add"])
    cat = find(p, "classes", "volshebnik")
    p.click(cat.buttons["add"])
    sheet(p, **{"ability__%s__base" % a: v for a, v in STATS})
    p.editor(False)
    p.check("HP max: level 1 = the maximum of the die d4 of the wizard + Con 2 (progression.md)", (4, 6), res(p, "hp"))
    p.check("spirit max: (level 1 + Cha +1) * 5", 10, res(p, "spirit")[1])
    p.check("mana max: the table of the wizard, level 1", 2, res(p, "mana")[1])
    p.check("balance max: no armor, no BP", 0, res(p, "balance")[1])
    p.check("AC front: 10 + Dex 2", "12", ac(p, "1"))
    p.check("AC flat-footed: 10, no Dex bonus", "10", ac(p, "8"))
    p.check("melee attack: BAB 0 + Str 2", "+2", par(p, "attack_melee"))
    p.check("initiative: Dex 2", "+2", par(p, "initiative"))
    p.check("CMB: BAB 0 + Str 2", "+2", par(p, "cmb"))
    p.check("CMD: 10 + 0 + Str 2 + Dex 2", "14", par(p, "cmd"))
    p.check("speed: 20 ft", "20", par(p, "speed"))


# ------------------------------------------------------------ training
def bar_buy(p, pid, value=None, text=None):
    """The row of the purchases on the Training tab: what, which, Buy; -> the price that was shown."""
    page = p.tab("training")
    bar = page.purchases
    if bar.what.currentData() != pid:
        p.choose(bar.what, value=pid)
    if value is not None and bar.choice.currentData() != value:
        p.choose(bar.choice, value=value)
    if text is not None:
        p.type(bar.text, text)
    price = number(bar.price.text())
    if not bar.button.isEnabled():
        return ("refused", bar.button.toolTip())
    p.click(bar.button)
    return price


def window_buy(p, pid, **values):
    """A purchase with its own window; -> the training it took."""
    page = p.tab("training")
    was = p.ch.training
    p.click(page.structured.buttons[pid])
    dlg = p.win.form_dialog
    fill(p, dlg, **values)
    p.click(dlg.save_button, force=True)
    if dlg.message.text():
        raise RuntimeError("%s refused: %s" % (pid, dlg.message.text()))
    return was - p.ch.training


@step("3", "buy with training")
def s3(p):
    r = bar_buy(p, "buy_hp")
    p.check("+1 HP above die 4 * level 1 is refused", "refused", r[0] if isinstance(r, tuple) else r)
    p.check("price of the armor grade 'light'", 250, bar_buy(p, "buy_armor_grade"))
    p.check("price of rank 1 of a normal skill: 20 * 1", 20, bar_buy(p, "buy_skill_rank", value="perception"))
    r = bar_buy(p, "buy_skill_rank", value="perception")
    p.check("rank 2 at level 1 is refused (ranks <= level)", "refused", r[0] if isinstance(r, tuple) else r)
    p.check("price of making a skill advanced: 40 + 20 * 0", 40, bar_buy(p, "promote_skill", value="search"))
    p.check("price of rank 1 of an advanced skill: 15 * 1", 15, bar_buy(p, "buy_skill_rank", value="search"))
    p.check("price of a base slot", 100, bar_buy(p, "buy_base_slot"))
    p.check("price of a language, 1 project: 30 * 1", 30, bar_buy(p, "buy_language", text="\u0420\u0430\u0433\u043c\u0430\u043b\u044c\u0441\u043a\u0438\u0439"))
    p.check("learn a spell of circle 1: 20 + 10, half with the book of the class", 15, window_buy(
        p, "learn_spell", name="Magic Weapon", circle=1))
    p.check("professionalism", 300, window_buy(p, "buy_professionalism"))
    p.check("training left: 1000-250-20-40-15-100-30-15-300", 230, p.ch.training)
    page = p.tab("training")
    p.check("training on the tab", True, "230" in page.summary.text())
    sk = p.tab("skills")
    names = {sk.rows[r][0]: sk.table.item(r, 3).text() for r in range(sk.table.rowCount())}
    p.check("Perception: rank 1 + Wis 0", "+1", names.get("perception"))
    p.check("Search: rank 1 + Int 3 + advanced 3", "+7", names.get("search"))
    p.check("AC cell 2 with the parry of the light grade: 10 + 2 + Dex 2", True, "14" in p.win.blocks["ac_block"].cells["2"].note.text())


# ------------------------------------------------------------ things
def ok_of(dlg):
    from PySide6.QtWidgets import QDialogButtonBox
    return dlg.findChild(QDialogButtonBox).button(QDialogButtonBox.Ok)


def quick(p, tab, button, name, **values):
    """"Create..." of the tab (package 79b): the type first, then the form of that type only; the thing is taken at once."""
    page = p.tab(tab)
    p.click(page.buttons[button])
    p.click(p.win.create_chooser.buttons["consumable" if values.pop("consumable", False) else "thing"])
    d = p.win.form_dialog
    charges, recharge, place = values.pop("charges", 0), values.pop("recharge", ""), values.pop("place", "")
    for sec in d.sections.values():                   # a folded part is opened by its title, as a player does
        if not sec.opened():
            p.click(sec.button)
    fill(p, d, name=name, **{("weight_l" if k == "weight" else k): v for k, v in values.items()})
    if charges:
        box = d.boxes["@usage"]
        p.type(box.uses, str(charges))
        p.choose(box.recharge, value=recharge)
    save(p, d)
    if place == "pouch" and not item(p, name).consumable:      # package 79b: a consumable is made in the pouch
        do(p, tab, name, "to_pouch")


def item(p, name):
    return next(i for i in p.ch.items if i.name == name)


def item_row(p, tab, name):
    page = p.tab(tab)
    i = next(r for r, x in enumerate(page.rows) if page.item_of(x[0]).name == name)
    p.row(page.table, i)
    page.table.selectRow(i)
    pump()
    return page


def do(p, tab, name, button):
    page = item_row(p, tab, name)
    p.click(page.buttons[button])
    return page


def cell(p, tab, name, col):
    page = p.tab(tab)
    i = next(r for r, x in enumerate(page.rows) if page.item_of(x[0]).name == name)
    return page.table.item(i, page.COLS.index(col)).text()


ROPE, WAND, STRONG, DUST = ("\u041c\u043e\u0442\u043e\u043a \u0432\u0435\u0440\u0451\u0432\u043a\u0438", "\u0416\u0435\u0437\u043b \u043e\u0433\u043d\u044f", "\u0411\u043b\u0430\u0433\u043e\u0441\u043b\u043e\u0432\u0435\u043d\u0438\u0435 \u0434\u043e\u043c\u0430",
                            "\u0410\u043b\u043c\u0430\u0437\u043d\u0430\u044f \u043f\u044b\u043b\u044c")
LEATHER, DAGGER, POTION = "\u041a\u043e\u0436\u0430\u043d\u0430\u044f \u0431\u0440\u043e\u043d\u044f", "\u041a\u0438\u043d\u0436\u0430\u043b", "\u0417\u0435\u043b\u044c\u0435 \u043b\u0435\u0447\u0435\u043d\u0438\u044f"


@step("4", "things: money, food, buying, all the tabs, weight")
def s4(p):
    bag = p.tab("inventory")
    p.type(bag.wealth.money, "100", enter=True)
    p.check("the money typed", 100, p.ch.coins)
    p.type(bag.wealth.count, "3", enter=True)
    p.type(bag.wealth.weight, "0.5", enter=True)
    p.check("food: 3 pieces by 0.5 = 1.5", True, "1.5" in bag.wealth.food_total.text().replace(",", "."))
    cat = find(p, "armor_shields", LEATHER)
    p.click(cat.buttons["buy"])
    p.check("leather bought for 1 (the catalog: 1 gp)", 99, p.ch.coins)
    cat = find(p, "weapons", DAGGER)
    p.click(cat.buttons["buy"])
    p.check("a dagger bought for 1", 98, p.ch.coins)
    cat = find(p, "items", POTION)
    if cat.buttons["buy"].isEnabled():
        p.click(cat.buttons["buy"])
    else:
        p.check("a potion without a price: Buy is grey with a reason", True, bool(cat.buttons["buy"].toolTip()))
        p.editor(True)
        p.click(cat.buttons["add"])
        p.editor(False)
    quick(p, "inventory", "new_item", ROPE, weight="10", quantity=2)
    quick(p, "inventory", "new_item", DUST, weight="0.5", quantity=3, consumable=True, place="pouch")
    quick(p, "inventory", "new_item", WAND, weight="1", charges=5, recharge="long_rest")
    p.answer(text=STRONG)
    p.click(p.tab("base").buttons["new_base_item"])
    p.check("the immaterial thing takes 1 slot of the base (5 + 1 bought)", (True, True),
            (item(p, STRONG).base_buff, "1" in p.tab("base").buy_slots.text() and "6" in p.tab("base").buy_slots.text()))
    p.tab("doll")
    do(p, "inventory", LEATHER, "equip")
    p.check("leather is worn", True, item(p, LEATHER).equipped)
    do(p, "inventory", DAGGER, "hands")
    p.check("the dagger is in a hand", True, item(p, DAGGER).in_hands)
    # 1.5 food + leather 10 + dagger 1 + rope 2 x 10 + dust 3 x 0.5 + wand 1 + potions 3 x 1 = 38
    p.check("the load: 1.5 + 10 + 1 + 20 + 1.5 + 1 + 3 = 38 of 129 (Str +2: 109 + 20)", True,
            "38" in p.tab("inventory").summary.text() and "129" in p.tab("inventory").summary.text())
    p.check("AC front: 10 + armor 2 + Dex 2", "14", ac(p, "2"))
    p.check("AC flat-footed: 10 + armor 2", "12", ac(p, "8"))
    p.check("balance max: armor 2 + BP 0", 2, res(p, "balance")[1])
    do(p, "inventory", WAND, "use")
    p.check("the wand: 5 charges - 1", True, "4" in cell(p, "inventory", WAND, "charges"))
    do(p, "inventory", WAND, "plus")
    do(p, "inventory", WAND, "minus")
    do(p, "inventory", WAND, "set_charges")
    p.type(p.win.item_dialog.number, "2")
    p.click(ok_of(p.win.item_dialog), force=True)
    p.check("the wand: 2 charges set", 2, item(p, WAND).usage.charges_current)
    do(p, "pouch", DUST, "use")
    p.check("the dust: 3 - 1", 2, item(p, DUST).quantity)
    do(p, "pouch", DUST, "to_bag")
    p.check("the dust goes to the bag", False, item(p, DUST).pouch)
    do(p, "inventory", DUST, "to_pouch")
    p.check("... and back", True, item(p, DUST).pouch)
    do(p, "inventory", ROPE, "to_base")
    p.check("the rope left at the base, one dust used: 38 - 20 - 0.5 = 17.5", True, "17.5" in p.tab("inventory").summary.text())
    do(p, "base", ROPE, "take")
    p.click(p.tab("inventory").buttons["drop_bag"])
    # the bag is dropped: the worn 10, the dagger 1 and the belt (dust 1 + potions 3) stay; the wand, the rope and the food do not
    p.check("the load without the bag: 10 + 1 + 1 + 3 = 15", True, " 15 " in p.tab("inventory").summary.text())
    p.click(p.tab("inventory").buttons["drop_bag"])
    do(p, "inventory", ROPE, "drop")
    p.check("the rope is thrown away", False, any(i.name == ROPE for i in p.ch.items))


def rest_long(p):
    p.click(p.win.blocks["combat"].buttons["rest"])
    page = p.win.page_windows["rest"].page
    p.click(page.buttons["long"])


@step("5", "a long rest, spells")
def s5(p):
    rest_long(p)
    p.check("after the long rest HP 6 / 6", (6, 6), res(p, "hp"))
    p.check("spirit 10 / 10", (10, 10), res(p, "spirit"))
    p.check("mana 2 / 2", (2, 2), res(p, "mana"))
    p.check("balance: armor 2 + BP ceil(6 / 4) = 2 -> 4 / 4", (4, 4), res(p, "balance"))
    p.check("the wand has its 5 charges again (long rest)", 5, item(p, WAND).usage.charges_current)
    sp = p.tab("spells")
    i = next(r for r, x in enumerate(sp.rows) if x[2] == "Magic Weapon")
    sp.table.selectRow(i)
    p.answer(yes=True, on_self=True)
    p.click(sp.buttons["cast"])
    p.check("a circle 1 spell costs 1 mana", 1, res(p, "mana")[0])
    p.check("... and the same balance", 3, res(p, "balance")[0])
    p.check("... overload 2 (two actions)", 2, p.ch.overload)
    p.check("a word that the spell was cast", True, "\u22121" in p.message())


# ------------------------------------------------------------ the fight
def attack(p, name):
    """The parts of a row of the attack list by the beginning of its button."""
    al = p.win.blocks["combat"].attack_list
    return next(w for w in al.widgets.values() if "button" in w and w["button"].text().startswith(name))


def hit(p, *rows, note=""):
    """The damage window: one number = the simple form, rows of (number, tag, tag) = the complex one."""
    p.click(p.win.blocks["combat"].buttons["take_damage"])
    d = p.win.blocks["resources"].dialog
    if len(rows) == 1 and not isinstance(rows[0], tuple):
        p.type(d.amount, str(rows[0]))
    else:
        p.click(d.form_button, force=True)
        for i, (n, *tags) in enumerate(rows):
            while len(d.rows) <= i:
                p.click(d.more, force=True)
            field, boxes, _how = d.rows[i]
            p.type(field, str(n))
            for k, t in enumerate(tags):
                d_i = boxes[k].findText(t)
                p.choose(boxes[k], index=d_i)
        if note:
            p.type(d.note, note)
    p.click(d.apply_button, force=True)
    text = d.message.text()
    p.click(d.done_button, force=True)
    return text


def heal(p, n):
    p.click(p.win.blocks["combat"].buttons["heal"])
    d = p.win.blocks["resources"].dialog
    p.type(d.amount, str(n))
    p.click(ok_of(d), force=True)


@step("6", "the fight: initiative, actions, attacks, damage, below 0, healing")
def s6(p):
    cb = p.win.blocks["combat"]
    p.click(cb.buttons["combat"])
    p.check("a combat started", True, p.ch.in_combat)
    p.check("3 actions", 3, len(cb.squares))
    p.check("1 reaction", 1, len(cb.reaction_squares))
    p.click(cb.squares[0])
    p.check("one action spent", 1, sum(bool(b.property("spent")) for b in cb.squares))
    p.click(cb.reaction_squares[0])        # package 79b: a menu - spend, or a free attack
    cb.reaction_acts["spend"].trigger()
    cb.menu.close()
    p.check("the reaction spent", 1, sum(bool(b.property("spent")) for b in cb.reaction_squares))
    a = attack(p, DAGGER)
    p.check("the dagger: BAB 0 + Str 2 (the program made the attack itself)", True, "+2" in a["button"].text())
    p.check("its damage 1d4 + 2", True, "1d4+2" in a["damage"].text())
    p.click(a["button"])
    p.check("the second attack of the round: -5", True, "\u22123" in attack(p, DAGGER)["button"].text() or "-3" in attack(p, DAGGER)["button"].text())
    un = attack(p, "\u0411\u0435\u0437\u043e\u0440\u0443\u0436")
    p.check("unarmed: 0 + 2 - 4 (level 0 of 4) - 5", True, "7" in un["button"].text())
    hit(p, 3)
    p.check("a hit of 3: HP 6 -> 3", 3, res(p, "hp")[0])
    p.check("... balance 3 -> 0, the cap of the fight 4 -> 3", (0, 3), res(p, "balance"))
    p.check("... exactly 0: no OT, no pain", (0, 0), (p.ch.trauma, sum(x.amount for x in p.ch.pain)))
    p.answer(choice="dying")
    hit(p, (4, "\u043e\u0433\u043e\u043d\u044c"), (2, "\u0440\u0443\u0431\u044f\u0449\u0438\u0439", "\u0445\u043e\u043b\u043e\u0434"))
    p.check("a hit of 4 fire + 2 slashing / cold: HP 3 - 6 = -3", -3, res(p, "hp")[0])
    p.check("... balance 0: OT +6", 6, p.ch.trauma)
    p.check("... one hit = pain 1", 1, sum(x.amount for x in p.ch.pain))
    p.check("melee attack: Str 2 - pain 1 - temporary pain 1 (floor(3 / 3))", "0", par(p, "attack_melee"))
    p.check("... the state chosen in the question", "dying", p.ch.negative_state)
    p.click(cb.buttons["zero"])
    p.check("a tick of dying: HP -3 - 2 = -5", -5, res(p, "hp")[0])
    p.check("... it hits the balance as usual: OT 6 + 2, pain 1 + 1", (8, 2), (p.ch.trauma, sum(x.amount for x in p.ch.pain)))
    p.check("... overload 2 - 1", 1, p.ch.overload)
    p.check("... the actions are back", 0, sum(bool(b.property("spent")) for b in cb.squares))
    heal(p, 5)
    p.check("healed 5: HP 0", 0, res(p, "hp")[0])
    p.check("... the state below 0 is gone", "", p.ch.negative_state or "")
    p.click(cb.buttons["combat"])
    p.check("the fight is over: the balance maximum is counted again: 2 + 2", (0, 4), res(p, "balance"))


def main():
    import p77_story2  # noqa: F401 - the second part of the steps
    import p77_story3  # noqa: F401 - the third part
    import p77_own  # noqa: F401 - the own entries of the player
    sys.stdout.reconfigure(encoding="utf-8")
    faulthandler.dump_traceback_later(int(os.environ.get("P77_HANGS", HANGS)), exit=True)
    last = sys.argv[1] if len(sys.argv) > 1 else ""
    keep, start = os.environ.get("P77_KEEP", ""), os.environ.get("P77_FROM", "")      # the files after every step: a later run goes on
    folder = None
    if start:
        folder = os.path.join(keep, "now")
        shutil.rmtree(folder, ignore_errors=True)
        shutil.copytree(os.path.join(keep, start), folder)
    p = Player("story", folder)
    ids = [x[0] for x in STORY]
    for sid, title, fn in STORY[ids.index(start) + 1 if start else 0:]:
        p.step = sid
        try:
            fn(p)
        except Exception as e:  # noqa: BLE001 - a finding; the next step goes on
            import traceback
            Player.errors.append((sid, "story", "%r %s" % (e, traceback.format_exc()[-600:])))
        if keep and not start:
            p.session.save()
            shutil.rmtree(os.path.join(keep, sid), ignore_errors=True)
            shutil.copytree(p.tmp, os.path.join(keep, sid))
        if sid == last:
            break
    for r in Player.rows:
        print("%s %s | %s | expected %s | shown %s" % ("ok  " if r[4] else "DIFF", r[0], r[1], r[2], r[3]))
    for e in Player.errors:
        print("ERROR", e)
    print("numbers %d, differ %d; errors %d" % (len(Player.rows), sum(not r[4] for r in Player.rows), len(Player.errors)))
    if os.environ.get("P77_JSON"):
        export(os.environ["P77_JSON"])
    if "--look" in sys.argv:
        look(p)
    return p


def look(p):
    """What the window shows now (to write the next step)."""
    for rid, row in p.win.blocks["resources"].rows.items():
        print(rid, row.value.text(), end="; ")
    print()
    for bid in ("parameters", "ac_block"):
        print(bid, {k: c.value.text() for k, c in p.win.blocks[bid].cells.items()})
    print(p.win.blocks["combat"].message.text(), "|", p.message())


if __name__ == "__main__":
    sys.modules["p77_story"] = sys.modules["__main__"]
    main()
