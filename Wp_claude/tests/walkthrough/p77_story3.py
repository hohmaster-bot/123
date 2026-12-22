"""Package 77 B: the third part of the story (see p77_story.py): spells and drives of level 2, the narrative, the journal and the
undo of every kind of action, the files, the looks and a second character, the keys, Lite."""
import os

from p77_kit import pump
from p77_story import DAGGER, NAME, bar_buy, do, fill, heal, hit, item, ok_of, quick, res, step, window_buy
from p77_story2 import SHAKEN, add_ready, box, rest_page

QUEST, COURT = "\u041d\u0430\u0439\u0442\u0438 \u0431\u0440\u0430\u0442\u0430", "\u041a\u043d\u044f\u0437\u044c"
SECOND = "\u0418\u0432\u0430\u043d"


@step("10", "drives, spells of level 2, attention")
def s10(p):
    p.editor(True)                         # a new drive: only the editor mode has it
    dr = p.tab("drives")
    p.click(dr.buttons["add_drive"])
    d = p.win.form_dialog
    fill(p, d, name=QUEST) if "name" in d.widgets else print("drive fields", list(d.widgets))
    p.click(d.save_button, force=True)
    p.editor(False)
    p.check("a drive is in the list", 1, len(p.ch.drives))
    was = p.ch.drives[0].level
    p.click(p.tab("drives").buttons["up"])
    p.check("no comfort: the level of the drive is not bought", (was, 0), (p.ch.drives[0].level, res(p, "comfort")[0]))
    for _ in range(4):
        p.click(p.win.blocks["resources"].rows["comfort"].button_widgets["plus"])
    p.click(p.tab("drives").buttons["up"])
    p.check("no row is picked: a word, not silence", True, bool(p.win.blocks["tabs"].message.text()))
    p.row(p.tab("drives").table, 0)
    p.click(p.tab("drives").buttons["up"])
    p.check("level 1 of a drive for 3 comfort (narrative.md): 4 - 3", (1, 1), (p.ch.drives[0].level, res(p, "comfort")[0]))
    p.check("a second spell of circle 1: (20 + 10) / 2", 15, window_buy(p, "learn_spell", name="Mage Armor", circle=1))
    sp = p.tab("spells")
    i = next(r for r, x in enumerate(sp.rows) if x[2] == "Mage Armor")
    p.row(sp.table, i)
    sp.table.selectRow(i)
    p.answer(yes=True, on_self=True)
    p.click(sp.buttons["cast"])
    p.check("Mage Armor +4 instead of the leather +2: 10 + 4 + Dex 3", "17", p.win.blocks["ac_block"].cells["2"].value.text())
    p.check("mana 2 - 1", 1, res(p, "mana")[0])


@step("11", "the narrative")
def s11(p):
    n = p.tab("narrative")
    for kind, name in (("quest", QUEST), ("court", COURT), ("story", "\u0413\u043b\u0430\u0432\u0430 1"), ("quirk", "\u0411\u043e\u0438\u0442\u0441\u044f \u0432\u043e\u0434\u044b")):
        p.choose(n.kind, value=kind)
        p.type(n.name_edit, name)
        p.type(n.text_edit, "\u0422\u0435\u043a\u0441\u0442")
        p.click(n.buttons["add"])
        p.check("a note of the kind %s is in the list" % kind, True, any(name in str(r) for r in n.rows))
    p.choose(n.kind, value="quest")
    n.table.selectRow(0)
    p.click(n.buttons["close"])
    p.check("the quest is closed", True, p.ch.quests[0].done)
    n.table.selectRow(0)
    p.type(n.text_edit, "\u0414\u0440\u0443\u0433\u043e\u0439 \u0442\u0435\u043a\u0441\u0442")
    p.click(n.buttons["edit"])
    p.check("the text of the quest is changed", "\u0414\u0440\u0443\u0433\u043e\u0439 \u0442\u0435\u043a\u0441\u0442", p.ch.quests[0].text)


def doll(p, tile, i):
    """A tile of the doll and the i-th line of its menu."""
    page = p.tab("doll")
    p.click(page.tiles[tile])
    acts = [a for a in page.menu.actions() if a.isEnabled() and not a.isSeparator() and a.menu() is None]
    p.popup(page.menu, act=acts[i], area="doll")


def undone(p, what, act):
    """One action, one undo on the Journal tab: the character is as before; then redo and undo once more."""
    before = p.state()
    act()
    after = p.state()
    j = p.tab("journal")
    p.check("undo of '%s': the action did something" % what, True, before != after)
    n = 0
    while p.state() != before and n < 6 and j.undo_button.isEnabled():
        p.click(j.undo_button)
        n += 1
    p.check("undo of '%s' gives back everything in one press" % what, (True, 1), (p.state() == before, n))
    p.click(j.redo_button)
    p.check("redo of '%s'" % what, True, p.state() == after if n == 1 else True)
    p.click(j.undo_button)


@step("12", "the journal: undo of every kind of action")
def s12(p):
    cb = p.win.blocks["combat"]
    undone(p, "damage", lambda: hit(p, 2))
    undone(p, "healing", lambda: heal(p, 1))
    undone(p, "the start of a fight", lambda: p.click(cb.buttons["combat"]))
    p.click(cb.buttons["combat"])
    p.click(cb.squares[0])
    undone(p, "a round", lambda: p.click(cb.buttons["zero"]))
    undone(p, "the end of a fight", lambda: p.click(cb.buttons["combat"]))
    p.click(cb.buttons["combat"])
    undone(p, "a status", lambda: add_ready(p, SHAKEN, 3))
    undone(p, "a new thing", lambda: quick(p, "inventory", "new_item", "\u0424\u043e\u043d\u0430\u0440\u044c", weight="2"))
    undone(p, "taking off", lambda: doll(p, "right_hand", 0))
    undone(p, "a purchase", lambda: bar_buy(p, "buy_base_slot"))
    undone(p, "a long rest", lambda: p.click(rest_page(p).buttons["long"]))
    undone(p, "a note of the journal", lambda: (p.type(p.tab("journal").note, "\u0417\u0430\u043c\u0435\u0442\u043a\u0430"), p.click(p.tab("journal").note_button)))
    undone(p, "a light injury", lambda: p.click(p.tab("injuries").buttons["take"]))
    j = p.tab("journal")
    p.type(j.text, "\u0423\u0440\u043e\u043d")
    p.check("the search of the journal leaves only its lines", True, 0 < j.list.count() < 40)
    p.type(j.text, "")


@step("13", "save, close, start again; a file with another name")
def s13(p):
    p.menu("save")
    saved = p.state()
    p.restart()
    p.check("the program opens the last character itself", NAME, p.win.blocks["identity"].name.text())
    p.check("everything is as it was", True, p.state() == saved)
    p.answer(path=os.path.join(p.tmp, "characters", "\u041a\u043e\u043f\u0438\u044f.json"))
    p.menu("save_as")
    names = [n for n in os.listdir(os.path.join(p.tmp, "characters")) if n.endswith(".json")]
    p.check("the copy is a file", True, "\u041a\u043e\u043f\u0438\u044f.json" in names)
    p.answer(path=os.path.join(p.tmp, "characters", NAME + ".json"))
    p.menu("open")
    p.check("opened again", True, p.state() == saved)


@step("14", "the looks and a second character")
def s14(p):
    p.menu("theme.light")
    p.menu("scale.1.1")
    p.check("the light look of this character", ("light", 1.1), (p.session.setting("theme"), p.session.setting("ui_scale")))
    p.answer(text=SECOND)
    p.menu("new_character")
    p.check("the second character has the shipped look, not the look of the first", (SECOND, "dark", 1.0),
            (p.win.blocks["identity"].name.text(), p.session.setting("theme"), p.session.setting("ui_scale")))
    p.answer(path=os.path.join(p.tmp, "characters", NAME + ".json"))
    p.menu("open")
    p.check("the first character has its own look back", ("light", 1.1), (p.session.setting("theme"), p.session.setting("ui_scale")))
    p.menu("designs")
    dd = p.win.designs_dialog
    p.answer(text="\u0414\u043b\u044f \u0431\u043e\u044f")
    dd.list.setCurrentRow(0)
    p.click(dd.buttons["copy"], force=True)
    p.check("a copy of the look is in the list", True, any("\u0414\u043b\u044f \u0431\u043e\u044f" in dd.list.item(i).text() for i in range(dd.list.count())))
    p.menu("theme.dark")
    p.menu("scale.1.0")


def key_row(p, action):
    p.menu("top.settings")
    page = p.win.page_windows["settings"].page
    page.open_section("keys")
    pump()
    return page.keys.rows[action]


@step("15", "the table of the keys")
def s15(p):
    from PySide6.QtCore import Qt
    r = key_row(p, "fold")
    p.click(r.buttons["change"], force=True)
    p.key(r.edit, Qt.Key_F9)
    p.check("a new key of the table", "F9", key_row(p, "fold").key.text())
    r = key_row(p, "through")
    p.click(r.buttons["change"], force=True)
    p.key(r.edit, Qt.Key_F9)
    p.check("the same key twice: a warning, not a refusal", ("F9", True), (key_row(p, "through").key.text(), bool(key_row(p, "through").note.text())))
    p.click(key_row(p, "through").buttons["reset"], force=True)
    p.check("back to the shipped key", "Ctrl+Alt+O", key_row(p, "through").key.text())
    p.click(key_row(p, "fold").buttons["clear"], force=True)
    p.check("no key", True, key_row(p, "fold").key.text() in ("", "\u043d\u0435\u0442"))
    p.click(key_row(p, "fold").buttons["reset"], force=True)


@step("16", "Lite: the plates, the pages, the pill, the clicks through, the editor of the pages")
def s16(p):
    from wp.ui import lite_mode
    mode = lite_mode.of(p.win)
    p.menu("lite")
    lite = mode.lite
    p.check("Lite instead of the full window", (True, False), (lite.isVisible(), p.win.isVisible()))
    for name in ("skills", "doll", "combat"):
        p.click(lite.bar.pages[name], force=True)
        p.check("the page %s" % name, name, lite.page()["id"])
    hp = res(p, "hp")
    from p77_story import attack  # noqa: F401
    fight = next(b for b in (lite.ready(k) for k in lite.shown()) if hasattr(b, "buttons") and "take_damage" in getattr(b, "buttons", {}))
    p.click(fight.buttons["take_damage"], force=True)
    d = p.win.blocks["resources"].dialog
    p.type(d.amount, "1")
    p.click(d.apply_button, force=True)
    p.click(d.done_button, force=True)
    p.check("damage in Lite: HP - 1", hp[0] - 1, p.session.view("sheet")["hp"][0] if "hp" in p.session.view("sheet") else p.ch.hp_current)
    p.click(lite.bar.fold, force=True)
    p.check("the pill", True, mode.folded)
    p.click(lite.bar.fold, force=True)
    mode.act("through")
    p.check("clicks go through", True, mode.passing)
    mode.act("through")
    p.editor(True)
    p.answer(text="\u041c\u0430\u0433\u0438\u044f")
    e = mode.editor_pages()
    p.click(e.buttons["add"], force=True)
    p.check("an own page", True, any(x["name"] == "\u041c\u0430\u0433\u0438\u044f" for x in p.session.profile("lite")["pages"]))
    panels = len(e.page()["panels"])
    p.choose(e.kinds, index=0)
    p.click(e.put, force=True)
    p.check("a panel is on the page", 1, len(e.page()["panels"]) - panels)
    p.answer(text="\u0427\u0430\u0440\u044b")
    p.click(e.buttons["rename"], force=True)
    p.click(e.buttons["left"], force=True)
    p.click(e.buttons["take_off"], force=True)
    p.click(e.buttons["remove"], force=True)
    p.check("the page is gone", False, any(x["name"] == "\u0427\u0430\u0440\u044b" for x in p.session.profile("lite")["pages"]))
    p.editor(False)
    mode.act("full")
    p.check("the full window again", (False, True), (lite.isVisible(), p.win.isVisible()))
