"""Package 77 D (the bugs the check found, through the window): the lenses, the level of a court, the quest of a drive; two weapons at
once; the fields of a weapon on the sheet; a hidden status; the buttons that erased a text or stayed silent; the size of a page window; two
copies of the program on one folder. See test_p77b."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402
from _p75_kit import ru, settle  # noqa: E402

from wp.app import status_list as sl, ui_data  # noqa: E402
from wp.model.character import Drive, Item, Status  # noqa: E402
from wp.commands.attack_cmds import UNARMED_COMBAT  # noqa: E402
from wp.model import screen_view  # noqa: E402
from wp.ui import app as program  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.page_window import open_page  # noqa: E402

S = Suite("test_p77c")


def page(w, name):
    tabs = w.blocks["tabs"]
    tabs.select(name)
    settle()
    return tabs.pages[name]


def note(p, kind, name, **more):
    """A new note by its kind, name and (a lens) number; picked in the table."""
    p.kind.setCurrentIndex(p.kind.findData(kind))
    p.name_edit.setText(name)
    if "max" in more:
        p.max.setValue(more["max"])
    p.buttons["add"].click()
    settle()
    p.table.setCurrentCell(p.table.rowCount() - 1, 0)


@S.case("lens", "narrative.md Lens: a new lens of 15 is 1/15; -1 -> 0/15 (at zero) and -1 again stays 0; +16 clicks -> 15/15 (full), cannot go "
        "to 16; its number is changed in its card", ("N 1/15", ("N 0/15", ru("tabs_page.narrative.state.lens_red")),
                                                     ("N 15/15", ru("tabs_page.narrative.state.lens_green")), 20))
def _():
    s, w, _p = kit.hero("lens")
    p = page(w, "narrative")
    note(p, "lens", "N", max=15)
    out = [p.table.item(0, 0).text()]
    for key, times in (("minus", 2), ("plus", 16)):
        for _i in range(times):
            p.buttons[key].click()
            settle(1)
            p.table.setCurrentCell(0, 0)
        out.append((p.table.item(0, 0).text(), p.table.item(0, 1).text()))
    d = p.act("card")
    d.widgets["max"].setValue(20) if hasattr(d.widgets["max"], "setValue") else d.widgets["max"].setText("20")
    d.save()
    return tuple(out) + (s.character.lenses[0].max,)


@S.case("court", "a court gets its level and tier in its card, in play (Skull 5t1, narrative.md)", "Skull 5t1")
def _():
    s, w, _p = kit.hero("court")
    p = page(w, "narrative")
    note(p, "court", "Skull")
    d = p.act("card")
    for key, v in (("level", 5), ("tier", 1)):
        d.widgets[key].setValue(v) if hasattr(d.widgets[key], "setValue") else d.widgets[key].setText(str(v))
    d.save()
    settle()
    return p.table.item(0, 0).text()


@S.case("quest", "the quest of a drive is taken in play: its text and its state in Russian in the table", ("Q 77", "taken", True))
def _():
    s, w, _p = kit.hero("quest")
    s.dispatch("add_entry", collection="drives", record=Drive("d77", "Drive 77", level=3))
    p = page(w, "drives")
    p.table.setCurrentCell(p.table.rowCount() - 1, 0)
    d = p.press("quest")
    d.widgets["quest"].setPlainText("Q 77")
    d.widgets["quest_state"].setCurrentIndex(d.widgets["quest_state"].findData("taken"))
    d.save()
    settle()
    got = s.character.drives[-1]
    return got.quest, got.quest_state, p.table.item(p.table.rowCount() - 1, p.COLS.index("quest")).text() == ru("choice.quest_state.taken")


def weapon(iid, hand, **more):
    return Item(iid, iid, kind="weapon", hands=1, groups=("basic_simple",), in_hands=True, hand=hand, damage_medium="1d6", **more)


def hits(w):
    """{(attack / off, id): the number of the button}."""
    return {k: num(r["button"].text().rsplit(" ", 1)[-1]) for k, r in w.blocks["combat"].attack_list.widgets.items() if k[0] in ("attack", "off")}


@S.case("twf", "combat.md Two-weapon fighting: two one-handed weapons -6 / -10; the light one in the off hand -4 / -8 (against the same attacks one "
        "by one); the button puts it off again; the off-hand attack is not pressed by itself and gets "
        "half of the Str bonus; its record keeps its grip (87B, owner: either weapon may begin)", ((-6, -10), (-4, -8), (0, 0), False, "one"))
def _():
    s, w, _p = kit.hero("twf")
    for it in s.character.items:
        if it.in_hands:
            s.dispatch("unequip_hands", iid=it.iid)
    out = []
    for light in (False, True):
        s.dispatch("add_entry", collection="items", record=weapon("main%d" % light, "right"))
        s.dispatch("add_entry", collection="items", record=weapon("off%d" % light, "left", finesse=light))
        settle()
        m, o = ("attack", "weapon:main%d" % light), "weapon:off%d" % light
        ws = w.blocks["combat"].attack_list.widgets
        one = hits(w)
        ws[m]["twf"].click()
        settle()
        two = hits(w)
        ws = w.blocks["combat"].attack_list.widgets
        out.append((two[m] - one[m], two[("off", o)] - one[("attack", o)]))
        pressed = ws[("off", o)]["button"].isEnabled()
        grip = next(r.grip for r in s.character.attacks if r.rid == o)
        ws[m]["twf"].click()
        settle()
        last = (hits(w)[m] - one[m], int(("off", o) in hits(w)))
        for iid in ("main%d" % light, "off%d" % light):
            s.dispatch("remove_item", iid=iid)
    return out[0], out[1], last, pressed, grip


def num(text):
    return int(text.replace("\u2212", "-").replace("+", ""))


@S.case("weapon-form", "the form of a weapon on the sheet has its critical range, damage type, finesse, enchantment and masterwork; saved", (18, True, True))
def _():
    s, w, _p = kit.hero("wform")
    s.dispatch("add_entry", collection="items", record=weapon("sw", "right"))
    s.set_editor_mode(True)
    d = open_form(w, "items", "sw")
    for key in ("dmg_type", "enchant", "range_ft"):
        assert key in d.widgets
    d.set_text("crit_range", "18")            # package 80: the crit range is chosen from a list
    d.widgets["finesse"].setChecked(True)
    d.widgets["masterwork"].setChecked(True)
    d.save()
    it = s.character.item("sw")
    return it.crit_range, it.finesse, it.masterwork


@S.case("keep-text", "narrative: Set text with an empty field does not erase the text: it puts it into the field and says so", ("story 77", "story 77", True))
def _():
    s, w, _p = kit.hero("keep")
    p = page(w, "narrative")
    p.kind.setCurrentIndex(p.kind.findData("story"))
    p.name_edit.setText("S")
    p.text_edit.setText("story 77")
    p.buttons["add"].click()
    settle()
    p.table.setCurrentCell(0, 0)
    p.buttons["edit"].click()
    return s.character.stories[0].text, p.text_edit.text(), w.blocks["tabs"].message.text() == ru("tabs_page.narrative.edit_hint")


@S.case("hide", "a status is hidden by its menu: it goes to the switched off ones and keeps working (buffs.md: hidden = display only); shown again", (
    (False, True, True), (True, True, False)))
def _():
    s, w, _p = kit.hero("hide")
    s.dispatch("add_entry", collection="statuses", record=Status(sid="s77", name="Status 77", active=True))
    out = []
    block = w.blocks["statuses"]
    for i in range(2):
        if i:
            block.toggle_off()             # the list of the switched off and hidden ones opened
        settle()
        chip = block.rows["s77"]["box"]
        chip.menu().acts["hide"].trigger()
        settle()
        shown, _off = sl.split(sl.items(s), sl.ALL)
        st = next(x for x in s.character.statuses if x.sid == "s77")
        out.append(("s77" in [x.key for x in shown], st.active, st.hidden))
    return tuple(out)


@S.case("window-size", "the windows Statuses, Rest and Injuries open at least 720 x 520 and no button is outside of them", [])
def _():
    from wp.ui.page_window import open_page
    _s, w, _p = kit.hero("size")
    bad = []
    for name in ("statuses", "rest", "injuries"):
        d = open_page(w, name)
        if d is None:
            bad.append((name, "none"))
            continue
        d.show()
        settle()
        if d.width() < 720 or d.height() < 520:
            bad.append((name, d.width(), d.height()))
        d.close()
    return bad


@S.case("attack-source", "combat.md General attack numbers: BAB 0, Str 10, Dex 18: melee 0 from Str; the sheet editor offers the abilities and the "
        "attacks of the character in Russian; Dex is chosen: melee +4; ranged from Str: 0; '-' again: melee 0, ranged 4",
        (True, True, (0, 4), (4, 0), (0, 4), {}))
def _():
    s, w, _p = kit.hero("source")
    s.set_editor_mode(True)
    s.dispatch("add_attack", iid="unarmed", group=UNARMED_COMBAT)
    for a, n in (("str", 10), ("dex", 18)):
        s.dispatch("edit_ability", name=a, base=n, damage=0, permanent=0)

    def numbers():
        return tuple(screen_view.attack_number(s.character, k)["total"] for k in ("melee", "ranged"))
    out = [numbers()]
    d = open_form(w, "sheet", "")
    box = d.widgets["melee_source"]
    names = [box.itemText(i) for i in range(box.count())]
    known = [box.itemData(i) for i in range(box.count())]
    for melee, ranged in (("dex", "str"), ("", "")):
        d = open_form(w, "sheet", "")
        for key, v in (("melee_source", melee), ("ranged_source", ranged)):
            d.widgets[key].setCurrentIndex(d.widgets[key].findData(v))
        d.save()
        out.append(numbers())
    return (not any("a" <= c <= "z" for n in names for c in n), any(k == "record:" + s.character.attacks[-1].rid for k in known)) + tuple(out) + (
        {k: v for k, v in s.character.attack_sources.items() if v},)


@S.case("form-gone", "a form is open and its record is taken away (undo of the purchase, delete): Save says so in words, nothing breaks, nothing "
        "changes", (False, ru("form.record_gone"), True))
def _():
    s, w, _p = kit.hero("gone")
    s.dispatch("add_entry", collection="items", record=Item(iid="g77", name="g77"))
    d = open_form(w, "items_own", "g77")
    d.set_text("name", "g78")
    p = page(w, "inventory")
    card = p.open_card(p.item_of("g77"))
    s.undo()
    before = s.character
    card.press("no_picture")
    return d.save(), d.message.text().lstrip("\u2716 "), s.character == before


@S.case("brand", "modules.md Ranniag: the brand is its own line of the item card; Classic: it stands after the name [77 brand]", (True, False, True))
def _():
    s, w, _p = kit.hero("brand")
    s.dispatch("add_entry", collection="items", record=Item(iid="g77", name="g77", brand="77 brand"))
    p = page(w, "inventory")
    row = next(i for i, r in enumerate(p.rows) if r[0] == "g77")
    line = ru("gear.hover.brand", name="77 brand")
    first = line in p.open_card(p.item_of("g77")).text.text()
    s.set_editor_mode(True)
    s.dispatch("catalog_add", **ui_data.take_params(s, "mechanics", "classic"))
    settle()
    return first, line in p.open_card(p.item_of("g77")).text.text(), "[77 brand]" in p.table.item(row, 0).text()


@S.case("hidden-pages", "the real (not quiet) window: a tab and an own window nobody sees are not drawn again at a change (a click took 0.7 s "
        "after a walk over the tabs); opened again they show it", (0, 0, True, True))
def _():
    s, w, _p = kit.hero("hidden")
    inv, rest = page(w, "inventory"), open_page(w, "catalogs")
    page(w, "skills")
    drawn = {"tab": 0, "window": 0}

    def count(target, key):
        old = target.refresh

        def new(session):
            drawn[key] += 1
            old(session)
        target.refresh = new
    count(inv, "tab")
    count(rest.page, "window")
    w.quiet = False
    s.dispatch("add_entry", collection="items", record=Item(iid="g77", name="g77"))
    settle()
    before = drawn["tab"], drawn["window"]
    w.blocks["tabs"].select("inventory")
    rest.show()
    settle()
    w.quiet = True
    after = drawn["window"] == 1
    rest.close()
    return before + (any(r[0] == "g77" for r in inv.rows), after)


@S.case("copies", "the program on a data folder where another copy runs: it asks; the same folder free again: it does not", (True, False))
def _():
    folder = os.path.join(kit.TMP, "copies")
    os.makedirs(folder, exist_ok=True)
    first, _other = program.second_copy(folder)
    asked = program.second_copy(folder)[1]
    first.unlock()
    third, again = program.second_copy(folder)
    third.unlock()
    return asked, again


@S.case("qt-words", "the buttons Qt writes itself (Yes / No, OK / Cancel) and the menu of a text field are in the language of the program: no Latin word "
        "in Russian; in English they are English again", ([], ["&Yes", "&No"]))
def _():
    from PySide6.QtWidgets import QInputDialog, QLineEdit, QMessageBox, QPushButton
    _s, w, _p = kit.hero("words")

    def yes_no():
        box = QMessageBox(QMessageBox.Question, "", "", QMessageBox.Yes | QMessageBox.No, w)
        return [b.text() for b in box.buttons()]
    ask = QInputDialog(w)
    ask.setLabelText("77")
    ask.show()
    settle()
    line = QLineEdit("77")
    menu = line.createStandardContextMenu()
    texts = yes_no() + [b.text() for b in ask.findChildren(QPushButton)] + [a.text().split("\t")[0] for a in menu.actions() if a.text()]
    ask.close()
    latin = [t for t in texts if t != "OK" and any("a" <= c.lower() <= "z" for c in t)]
    w.set_setting("language", "en")
    return latin, yes_no()


if __name__ == "__main__":
    code = S.run()
    shutil.rmtree(kit.TMP, ignore_errors=True)
    sys.exit(code)
