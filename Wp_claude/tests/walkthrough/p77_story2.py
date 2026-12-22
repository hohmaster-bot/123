"""Package 77 B: the second half of the story (see p77_story.py): statuses, rests, the level, the race, the narrative, the journal,
the files, the looks, the keys, Lite."""
from p77_kit import number, pump
from p77_story import DAGGER, ac, attack, bar_buy, find, item, ok_of, par, res, rest_long, sheet, step

HASTE = "\u0423\u0441\u043a\u043e\u0440\u0435\u043d\u0438\u0435"
TIRED, SHAKEN, BLEEDING = "\u0423\u0442\u043e\u043c\u043b\u0451\u043d", "\u041f\u043e\u0442\u0440\u044f\u0441\u0451\u043d", "\u041a\u0440\u043e\u0432\u043e\u0442\u0435\u0447\u0435\u043d\u0438\u0435"
CYCLE = "\u041a\u043e\u043d\u0435\u0446 \u0446\u0438\u043a\u043b\u0430"
OWN_STATUS = "\u0411\u043e\u0435\u0432\u0430\u044f \u0441\u0442\u043e\u0439\u043a\u0430"


def pain(p):
    return sum(x.amount for x in p.ch.pain)


def status(p, name):
    return next((s for s in p.ch.statuses if s.name == name), None)


def box(p, name):
    """The box of a status in the block of statuses."""
    from wp.ui.status_list import StatusBox
    pump()
    return next((b for b in p.win.blocks["statuses"].findChildren(StatusBox) if b.it.name == name and b.isVisibleTo(p.win)), None)


def add_ready(p, text, end=None, page="basic"):
    """"+ Status": a ready one; end = rounds or the id of an end."""
    st = p.win.blocks["statuses"]
    p.click(st.add)
    d = p.win.status_add
    if d.page != page:
        p.click(d.pages[page], force=True)
    p.type(d.search, text)
    i = next(i for i, r in enumerate(d.rows) if text.lower() in r[1].lower())
    p.row(d.list, i)
    if end is not None:
        if isinstance(end, int):
            p.type(d.end, str(end))
        else:
            p.choose(d.end, value=end)
    p.click(d.ok, force=True)
    return d


def click_end(p, name):
    p.click(box(p, name).on)


@step("7", "statuses: a ready one, an own one, all the ends")
def s7(p):
    cb = p.win.blocks["combat"]
    # after the fight: Str +2, BAB 0, pain 2, HP 0 (no temporary pain)
    p.check("melee attack: 0 + 2 - pain 2", "0", par(p, "attack_melee"))
    add_ready(p, HASTE, 2, page="catalog")
    p.check("Haste: the dagger 0 + 1", True, "+1" in attack(p, DAGGER)["button"].text())
    p.check("the general melee number has no bonus of a status (combat.md 'General attack numbers', Q519)", "0", par(p, "attack_melee"))
    p.check("Haste: AC front 14 + 1 dodge", "15", ac(p, "2"))
    p.check("Haste: no dodge when flat-footed", "12", ac(p, "8"))
    p.check("Haste: Reflex Dex 2 - pain 2 + 1", "+1", par(p, "ref"))
    p.check("Haste: speed 20 + 30 (its text leaves the doubled limit to the player)", "50", par(p, "speed"))
    p.check("Haste: 2 rounds are shown", True, "2" in box(p, HASTE).info.text())
    # an own one: +2 to Strength for 1 round, then a ready one
    st = p.win.blocks["statuses"]
    p.click(st.add)
    d = p.win.status_add
    p.click(d.pages["new"], force=True)
    p.click(d.ok, force=True)
    p.check("a status without a name: a word, nothing made", (True, 1 + 1), (bool(d.message.text()), len(p.ch.statuses)))
    p.type(d.name, OWN_STATUS)
    p.type(d.text, "\u0421\u0432\u043e\u0439 \u0442\u0435\u043a\u0441\u0442")
    p.choose(d.effect.target, value="stat:str")
    p.type(d.effect.value, "2")
    p.click(d.effect.plus, force=True)
    p.choose(d.after, value="fatigued")
    p.type(d.end, "1")
    p.click(d.ok, force=True)
    p.check("own status: Str 14 + 2 = +3: 3 - 2", "+1", par(p, "attack_melee"))
    p.click(cb.buttons["combat"])
    p.click(cb.buttons["zero"])
    p.check("after 1 round the own status is over, the ready one came: Str 14 - 2 = +1: 1 - 2", "-1", par(p, "attack_melee"))
    p.check("... it is in the list", True, box(p, TIRED) is not None)
    p.click(cb.buttons["zero"])
    p.check("after 2 rounds Haste is over: 1 - 2", "-1", par(p, "attack_melee"))
    p.check("... Dex 14 - 2 = +1: AC 10 + 2 + 1", "13", ac(p, "2"))
    click_end(p, TIRED)
    p.check("ended by the cross: 2 - 2", "0", par(p, "attack_melee"))
    # until the end of the fight
    add_ready(p, SHAKEN, "end_of_combat")
    p.check("Shaken: the dagger 0 - 2", True, "\u22122" in attack(p, DAGGER)["button"].text() or "-2" in attack(p, DAGGER)["button"].text())
    p.check("Shaken: Fortitude 2 - 2 - 2", "-2", par(p, "fort"))
    p.click(cb.buttons["combat"])
    p.check("the fight is over, the status too", "0", par(p, "attack_melee"))
    # bleeding: 1d4 a round, by hand until ended
    add_ready(p, BLEEDING)
    p.check("Bleeding is on", True, status(p, BLEEDING).active)
    b = box(p, BLEEDING)
    p.click(b.name)
    p.check("a click opens the window of statuses", True, "statuses" in p.win.page_windows)
    click_end(p, BLEEDING)


def rest_page(p):
    if "rest" not in p.win.page_windows or not p.win.page_windows["rest"].isVisible():
        p.click(p.win.blocks["combat"].buttons["rest"])
    return p.win.page_windows["rest"].page


def cycle_end(p):
    p.click(p.win.blocks["combat"].buttons["rare"])
    p.popup(p.win.blocks["combat"].menu, CYCLE, area="combat")


@step("8", "rests, an injury, the end of the cycle, the level")
def s8(p):
    p.click(rest_page(p).buttons["short"])
    d = rest_page(p).dialog
    p.type(d.counts["pain"], "1")
    p.type(d.counts["heal"], "1")
    p.click(ok_of(d), force=True)
    # free: HP +(2 + 1), BP +1 -> 3; pain 1 BP, another heal 1 BP
    p.check("short rest: HP 0 + 3 + 3", (6, 6), res(p, "hp"))
    p.check("short rest: BP 2 + 1 - 2", 1, p.ch.bp_current)
    p.check("short rest: pain 2 - 1", 1, pain(p))
    p.check("balance maximum: armor 2 + BP 1", 3, res(p, "balance")[1])
    inj = p.tab("injuries")
    p.choose(inj.severity, value="light")
    p.click(inj.buttons["take"])
    p.check("a light injury takes 2 OT: 8 - 2", 6, p.ch.trauma)
    p.type(inj.ot_edit, "-1")
    p.click(inj.ot_button)
    p.check("OT by hand: -1", 5, p.ch.trauma)
    rest_long(p)
    p.check("long rest: pain 0, OT and the injury stay", (0, 5, 1), (pain(p), p.ch.trauma, len(p.ch.injuries)))
    p.check("long rest: HP, mana, balance full", ((6, 6), (2, 2), (4, 4)), (res(p, "hp"), res(p, "mana"), res(p, "balance")))
    p.answer(yes=True)
    cycle_end(p)
    p.check("the end of the cycle: attention 1 (level 1)", 1, p.ch.attention)
    p.row(p.tab("injuries").table, 0)
    bar = p.tab("training").structured
    p.check("attention buys: the buttons came alive", True, bar.buttons["raise_heal_rating"].isEnabled())
    sheet(p, xp_add=1700)
    p.editor(False)
    was = p.ch.training
    xs = p.win.blocks["experience_strip"]
    p.click(xs.level_button)
    p.type(xs.dialog.roll, "3")
    p.click(ok_of(xs.dialog), force=True)
    p.check("level 2; 1700 - 1000 of experience", (2, 700), (p.ch.level, p.session.view("training")["experience"]["total"]))
    p.check("training: 100 x 2", 200, p.ch.training - was)
    p.check("HP maximum: (4 + 2) + (3 + 2); the current ones stay", (6, 11), res(p, "hp"))
    p.check("mana maximum: the table of the wizard, level 2", 4, res(p, "mana")[1])
    p.check("spirit maximum: (2 + 1) x 5", 15, res(p, "spirit")[1])
    p.check("balance maximum: armor 2 + BP 2 of ceil(11 / 4) = 3", 4, res(p, "balance")[1])
    p.editor(True)
    p.menu("class_card")
    from p77_story import fill, save
    d = p.win.form_dialog
    fill(p, d, bab=1, will=3)
    save(p, d)
    p.editor(False)
    p.check("the class card: BAB 1 + Str 2", "+3", par(p, "attack_melee"))
    p.check("the class card: Will 3 + Wis 0", "+3", par(p, "will"))
    p.check("buy +1 HP: 50, now it is possible (3 of 4 on the die)", 50, bar_buy(p, "buy_hp"))
    p.check("HP maximum 12", 12, res(p, "hp")[1])
    r = bar_buy(p, "buy_hp")
    p.check("one more is above die x level: refused", "refused", r[0] if isinstance(r, tuple) else r)


@step("9", "the race")
def s9(p):
    from PySide6.QtWidgets import QTableWidgetItem  # noqa: F401
    p.editor(True)
    cat = find(p, "races", "silver_elf", packs=True)
    p.answer(yes=True)
    p.click(cat.buttons["add"])
    p.editor(False)
    race = p.tab("race")
    p.check("the race is on its tab", True, "\u044d\u043b\u044c\u0444" in race.table.item(0, 0).text())
    # silver elf: Str +2, Dex +2, Wis -2, HP +4 (the text of the race)
    p.check("HP maximum: 12 + 4 of the race", 16, res(p, "hp")[1])
    p.check("melee: BAB 1 + Str 16 (+3)", "+4", par(p, "attack_melee"))
    p.check("AC front: 10 + 2 + Dex 16 (+3)", "15", ac(p, "2"))
    p.check("initiative: Dex +3", "+3", par(p, "initiative"))
    p.check("Will: 3 + Wis 8 (-1)", "+2", par(p, "will"))
    p.check("CMD: 10 + 1 + 3 + 3", "17", par(p, "cmd"))
    p.check("damage of the dagger: 1d4 + 3", True, "1d4+3" in attack(p, DAGGER)["damage"].text())
    p.check("the load: armor 10 + dagger 1 + wand 1 + dust 2 x 0.5 + potions 3 + food 1.5 = 17.5 of 119 + 20", True,
            "17.5" in p.tab("inventory").summary.text() and "139" in p.tab("inventory").summary.text())
