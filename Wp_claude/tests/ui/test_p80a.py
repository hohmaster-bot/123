"""Package 80 part 0, through the window: an own weapon made and changed in play attacks (0.1); the radial menu of the
pages in the full window offers its tabs and Lite has the page of the spells (0.2); the column of the module (0.4); the
attacks under the statuses below 1920 px and the chosen fields of a weapon (0.5); a spell with its own cost (0.6); a
maneuver that is an attack (0.8). Numbers by hand: Str 10 (+0), Dex 14 (+2), BAB 0.
Run: python Wp_claude/tests/ui/test_p80a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from wp.app import lite_data as ld  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.core.natural import NaturalAttack  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.model.character import Feat, Spell  # noqa: E402
from wp.ui import quick_run  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402

from _p75_kit import lite, settle  # noqa: E402
from test_p79ba import attack, hero, item, make  # noqa: E402
from test_p79be import Box  # noqa: E402

S = Suite("test_p80a")


def held(tag, **changes):
    """An own weapon made with the form and taken in the hands, out of the editor mode."""
    s, w = hero(tag, **changes)
    make(w, "weapon", {"name": "Saw", "damage_medium": "1d8", "damage_small": "1d6", "hands": "1", "dmg_type": "S"})
    it = item(s, "Saw")
    assert s.dispatch("equip_hands", iid=it.iid).ok
    w.character_changed()
    kit.settle()
    return s, w, it


@S.case("short-form", "the short form of an own weapon in play: groups, dice, types, crit; the attack row follows",
        ((False, True), ("1d10", 19, 3, "P/S"), ("1d10", 19, 3)))
def _():
    s, w, it = held("short")
    d = open_form(w, "items_own", it.iid)
    d.set_text("kind", "misc")
    hidden = d.widgets["damage_medium"].isVisibleTo(d)
    d.set_text("kind", "weapon")
    shown = d.widgets["damage_medium"].isVisibleTo(d)
    d.set_text("damage_medium", "1d10")
    d.set_text("crit_range", "19")
    d.set_text("crit_mult", "3")
    d.set_text("dmg_type", "P/S")
    assert d.save(), d.message.text()
    now = item(s, "Saw")
    r = attack(s, it.iid)
    return ((hidden, shown), (now.damage_medium, now.crit_range, now.crit_mult, now.dmg_type),
            (r["dice"], r["crit_range"], r["crit_mult"]))


@S.case("untouched", "a form saved without a change writes nothing: the type text and the crit stay as they were", (0, "S"))
def _():
    s, w, it = held("untouched")
    d = open_form(w, "items_own", it.iid)
    assert d.save(), d.message.text()
    return len(d.results), item(s, "Saw").dmg_type


@S.case("no-group", "every group taken off a weapon: it is a simple one, its attack stays, no penalty", ("basic_simple", True))
def _():
    s, w, it = held("nogroup")
    before = attack(s, it.iid)["to_hit"]
    d = open_form(w, "items_own", it.iid)
    d.widgets["groups"].remove_row(0)
    assert d.save(), d.message.text()
    r = attack(s, it.iid)
    from wp.app import attack_rows as ar
    return next(x for x in ar.rows(s) if x.get("weapon") == it.iid)["group"], r["to_hit"] == before and r["available"]


@S.case("ticks", "the damage types are ticks with words; the crit range and the multiplier are lists", (
        ("piercing", "slashing"), "19-20", "x2", "1d8"))
def _():
    s, w, it = held("ticks")
    d = open_form(w, "items_own", it.iid)
    ticks = d.widgets["dmg_type"]
    ticks.set_value("P/S")
    box = d.widgets["crit_range"]
    box.setCurrentIndex(box.findData("19"))
    return ticks.ticked(), box.currentText(), d.widgets["crit_mult"].currentText(), d.widgets["damage_medium"].placeholderText()


@S.case("tabs-menu", "the full window: the menu of the pages holds its tabs; a press opens one; more than twelve = the "
        "next wheel", (True, True, "inventory", 2))
def _():
    s, w = hero("tabsmenu")
    m = rm.menu(s, "pages")
    block = w.blocks["tabs"]
    cells = rm.items(s, w.tr, m, lite=False, tabs=block.open_tabs())
    same = [c["id"] for c in cells] == ["tab:" + t for t in block.open_tabs()]
    from wp.ui.radial_window import open_menu
    menu = open_menu(w, "pages")
    wheels = len(menu.circles)
    menu.cancel()
    panel = w.blocks["quick_access"].panel
    quick_run._page(panel, 0, next(c for c in cells if c["id"] == "tab:inventory"))
    kit.settle()
    return same, len(cells) > 12, block.tab, wheels


@S.case("spells-page", "Lite: the page of the spells comes with the first spell, its key is F5", (
        ("combat", "skills", "doll"), ("combat", "skills", "doll", "spells"), "F5", False, True))
def _():
    from wp.app import key_table as kt
    s, w, m = lite("spellpage")
    s.subscribe(m.on_topics)                  # the program does it at its start (LiteMode.start)
    s.new("Plain", replace(s.character, spells=()))
    w.character_changed()
    settle()
    before, without = tuple(p["id"] for p in ld.pages(s)), "page:spells" in m.wanted()
    assert s.dispatch("add_entry", collection="spells", record=Spell("ray", "Ray", 1)).ok
    settle()
    after, with_ = tuple(p["id"] for p in ld.pages(s)), "page:spells" in m.hotkeys.keys
    return before, after, kt.key_of(s, "page:spells"), without, with_


@S.case("module-column", "package 86: no module column; a row of another module names it on hover", (False, True))
def _():
    s, w = hero("module")
    page = w.blocks["tabs"].tab_page("training")

    def tips():
        return "".join(page.catalog.item(i, 0).toolTip() for i, r in enumerate(page.cat_rows) if r[1] == "Psi drill")
    one = "psionics" in tips().lower()
    make(w, "training", {"name": "Psi drill", "price": "5", "module": "psionics"}, take=False)
    page.show_locked.setChecked(True)
    page.refresh(s)
    return one, tips() != ""


def armed(tag):
    """Seven attack rows: the saw, the fist and five natural attacks."""
    s, w, it = held(tag)
    claws = Feat("claws", "Claws", natural_attacks=tuple(
        NaturalAttack(nid="n%d" % i, name=n, dice="1d4") for i, n in enumerate(("Claw", "Bite", "Tail", "Wing", "Horn"))))
    ch = s.character
    s.character = replace(ch, feats=ch.feats + (claws,), statuses=ch.statuses + (Status("a", "Haste", active=True),
                                                                                 Status("b", "Fear", active=True)))
    w.character_changed()
    kit.settle()
    return s, w, it


def four_seen(w):
    """Four attack rows visible without scrolling."""
    c = w.blocks["combat"]
    return c.scroll_area.viewport().height() >= c.attack_list.height_of(4, c.scroll_area.viewport().width())


@S.case("attacks-place", "below 1920 the attacks stand under the statuses, four are seen at 1366x768; at 1920 they are "
        "in the block of actions; a screen the player arranged keeps them there", (
        (True, True), (True, "attacks"), (False,), True, (False,)))
def _():
    s, w, _it = armed("place")
    seen = []
    for size in ((1366, 768), (1920, 1080)):
        w.resize(*size)
        kit.settle()
        col = next(c for c in w.board.columns() if "statuses" in c)
        if size[0] < 1920:
            seen.append((w.board.attacks.taken(), four_seen(w)))
            seen.append((col.index("attacks") == col.index("statuses") + 1, col[col.index("statuses") + 1]))
        else:
            seen.append((w.board.attacks.taken(),))
    w.resize(1024, 700)
    kit.settle()
    narrow = w.blocks["combat"].folded or "attacks" in next(c for c in w.board.columns() if "statuses" in c)
    s.set_editor_mode(True)
    assert w.session_settings("layout_edit", mode="classic", pid=s.profile("classic")["id"], collection="panels",
                              item_id="statuses", dock="right").ok
    s.set_editor_mode(False)
    w.resize(1366, 768)
    kit.settle()
    return tuple(seen[:2]) + (seen[2], narrow, (w.board.attacks is not None and w.board.attacks.taken(),))


@S.case("spell-ki", "a spell that costs its own resource: made in the form, cast spends it and no mana; the third is "
        "refused", ((2, 1, 0, 9), False, True))
def _():
    s, w = hero("spellki", caster="mana", mana=Pool(9, 9))

    def cost(d):
        box = d.boxes["@cost"]
        assert box.select("grant")
        box.name.setText("Ki")
        box.maximum.setText("2")
    make(w, "spell", {"name": "Fist", "circle": "1"}, boxes=cost)
    sp = next(x for x in s.character.spells if x.name == "Fist")

    def ki():
        return next(p.current for p in s.character.pools if p.name == "Ki")
    had = [ki()]
    assert s.dispatch("cast_spell", spid=sp.spid).ok
    had.append(ki())
    assert s.dispatch("cast_spell", spid=sp.spid).ok
    had.append(ki())
    mana = s.character.mana.current
    from wp.app import ui_data
    offer = ui_data.cast_offer(s, sp.spid)
    return tuple(had) + (mana,), s.dispatch("cast_spell", spid=sp.spid).ok, offer["refusal"] is not None


@S.case("spell-charges", "a spell with its own charges: two casts, the third refused; a rest of its rule returns them",
        ((True, True, False), 2))
def _():
    s, w = hero("spellch", caster="mana", mana=Pool(9, 9))

    def cost(d):
        box = d.boxes["@cost"]
        assert box.select("charges")
        box.charges.setValue(2)
        box.recharge.setCurrentIndex(box.recharge.findData("long_rest"))
    make(w, "spell", {"name": "Spark", "circle": "1"}, boxes=cost)
    sp = next(x for x in s.character.spells if x.name == "Spark")
    casts = tuple(s.dispatch("cast_spell", spid=sp.spid).ok for _ in range(3))
    from wp.model import usage as us
    after = us.recharge(s.character, "long_rest")
    return casts, next(x for x in after.spells if x.spid == sp.spid).usage.charges_current


def mover(tag):
    s, w, it = held(tag)
    w.clipboard = Box()
    w.set_setting("roll_damage", False)
    assert s.dispatch("add_maneuver", name="Trip", required_tags=["basic_simple"], to_hit=1, cost_actions=1).ok
    assert s.dispatch("add_maneuver", name="Shout").ok
    w.character_changed()
    kit.settle()
    mids = {m.name: m.mid for m in s.character.maneuvers}
    return s, w, mids


@S.case("maneuver-attack", "in combat copying a maneuver with weapon tags is an attack: the second one is at -5 and the "
        "series moves; one without tags and to-hit is only copied; out of combat only a copy", (
        ("+1", "-4", 2), 2, 0, 0))
def _():
    s, w, mids = mover("moves")
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    out = []
    for _i in range(2):
        rc.copy_maneuver(w, mids["Trip"])
        kit.settle()
        out.append(w.clipboard.text.split("1d20cs>20")[1].split(" ")[0])
    count = s.character.iterative_count
    rc.copy_maneuver(w, mids["Shout"])
    same = s.character.iterative_count
    assert s.dispatch("end_combat").ok
    w.character_changed()
    rc.copy_maneuver(w, mids["Trip"])
    return tuple(out) + (count,), same, s.character.iterative_count, 0


@S.case("maneuver-tick", "the form shows the tick as it holds now; unticked, the maneuver is only copied; saved untouched "
        "it stays not said", ((True, False), None, False, 0))
def _():
    s, w, mids = mover("tick")
    s.set_editor_mode(True)
    d = open_form(w, "maneuvers", mids["Trip"])
    on = d.widgets["counts_attack"].isChecked()
    assert d.save(), d.message.text()
    said = next(m for m in s.character.maneuvers if m.name == "Trip").counts_attack
    shout = open_form(w, "maneuvers", mids["Shout"]).widgets["counts_attack"].isChecked()
    d = open_form(w, "maneuvers", mids["Trip"])
    d.set_text("counts_attack", False)
    assert d.save(), d.message.text()
    s.set_editor_mode(False)
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    rc.copy_maneuver(w, mids["Trip"])
    return (on, shout), said, next(m for m in s.character.maneuvers if m.name == "Trip").counts_attack, \
        s.character.iterative_count


@S.case("new-of-untyped", "catalog > New entry: a kind \"Create...\" has no type for (packs: a race; damage types) opens its "
        "form, the others the chooser", (True, True, True))
def _():
    s, w = hero("newpack")
    s.set_editor_mode(True)
    from wp.ui import page_window
    page = page_window.open_page(w, "catalogs").page
    page.show_packs(True)
    w.form_dialog = w.create_chooser = None
    page.act("new_entry")
    packs = w.form_dialog is not None and w.create_chooser is None
    page.show_packs(False)
    page.kind.setCurrentIndex(page.kind.findData("damage_types"))
    w.form_dialog = None
    page.act("new_entry")
    types = w.form_dialog is not None and w.create_chooser is None
    page.kind.setCurrentIndex(page.kind.findData("items"))
    page.act("new_entry")
    return packs, types, w.create_chooser is not None


@S.case("amount-focus", "the window of Heal opens with the cursor in the number: 2 and Enter heal at once (HP 5 -> 7 of 8)",
        (True, 7))
def _():
    s, w = hero("amountfocus")
    assert s.dispatch("set_value", resource="hp", value=5).ok
    w.quiet = False
    block = w.blocks["resources"]
    dlg = block.press("hp", "heal")
    kit.settle()
    focus = dlg.focusWidget() is dlg.amount
    QTest.keyClicks(dlg.focusWidget(), "2")
    QTest.keyClick(dlg.focusWidget(), Qt.Key_Return)
    kit.settle()
    w.quiet = True
    return focus, s.character.hp_current


@S.case("indented-name", "a narrow table: an indented name (a spell under its circle) keeps room for the indent and its "
        "first word", True)
def _():
    from PySide6.QtWidgets import QTableWidget, QTableWidgetItem

    from wp.ui.flow_layout import fill_width, fit_columns
    text = "    Mage Hand"
    t = QTableWidget(1, 2)
    t.setItem(0, 0, QTableWidgetItem(text))
    fit_columns(t)
    fill_width(t)
    fm = t.fontMetrics()
    return t.filler.least_first() >= t.filler.base[0] - fm.horizontalAdvance(text) + fm.horizontalAdvance("    Mage")


@S.case("create-focus", "Create... > a thing: the form opens with the cursor in the name, typed words land there",
        (True, "Rope"))
def _():
    from wp.ui.create_dialog import open_view
    s, w = hero("createfocus")
    w.quiet = False
    dlg = open_view(w, "thing", take=True)
    kit.settle()
    name = dlg.widgets["name"]
    got = dlg.focusWidget() is name
    QTest.keyClicks(dlg.focusWidget(), "Rope")
    text = name.text()
    dlg.reject()
    w.quiet = True
    return got, text


@S.case("delete-open", "Characters...: the open character is deleted (a yes): no error, another one is open",
        (True, True, False))
def _():
    from wp.ui.characters_dialog import open_characters
    s, w = hero("deleteopen")
    w.files.new_character("Second")
    w.files.open_name("Hero")
    assert w.session_settings("note_add", target="resources", text="!").ok     # its own note: it leaves with it
    kit.settle()
    dlg = open_characters(w)
    w.ask = lambda _text: True
    errors, hook = [], sys.excepthook
    sys.excepthook = lambda *a: errors.append(a[1])
    try:
        dlg._delete("Hero")
        kit.settle()
    except Exception as e:  # noqa: BLE001
        errors.append(e)
    finally:
        sys.excepthook = hook
    return not errors, s.name == "Second" and s.character is not None, "Hero" in s.list_characters()


if __name__ == "__main__":
    sys.exit(S.run())
