"""Package 74, part A through the WINDOW: what the cells of the quick access panel run, the keys, the menu (UI/DESIGN_SYSTEM.md
10.4). Expected values by hand from the package text. The size and the look: test_p74d.py.
Run: python Wp_claude/tests/ui/test_p74a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
from _p74_kit import (CTRL, QLineEdit, QPixmap, QTest, Qt, TMP,  # noqa: E402
                      click, hero, old_buttons, put, qc, settle, things)

S = Suite("test_p74a")


# ------------------------------------------------------------------ what a cell runs
@S.case("empty", "10.4: 8 cells in one row at the bottom of the centre column; a click on an empty one opens the chooser with "
        "the eight kinds; nothing is run", (8, 1, "quick", True, ["all"] + list(qc.KINDS), 0))
def _():
    s, w, p = hero("empty")
    n = len(s.character.log)
    click(p, 0)
    return p.data["cells"], p.data["rows"], w.board.columns()[1][-1], p.dialog.isHidden(), list(p.dialog.kinds), \
        len(s.character.log) - n


@S.case("command", "a command cell: Take damage opens the damage window; Rest its window; an action is spent; start of the combat",
        ("DamageWindow", True, 1, True))
def _():
    s, w, p = hero("command")
    for i, c in enumerate(("take_damage", "rest", "spend_action", "combat")):
        put(p, i, "command", c)
    click(p, 0)
    name = type(w.blocks["resources"].dialog).__name__
    click(p, 1)
    rest = "rest" in w.page_windows
    click(p, 3)
    click(p, 2)
    c = s.view("combat")
    return name, rest, sum(1 for _n, spent in c["action_squares"] if spent), c["in_combat"]


@S.case("migrate", "the old quick buttons stand in the first cells on reading, in their order; the one under a resource stays "
        "there; a press runs the button (mana 8 - 2 = 6), one undo; nothing is saved by the reading; a change keeps them",
        (["Drink", "Drop"], True, 6, 8, None, ["macro", "macro", "command"]))
def _():
    s, w, p = hero("migrate", before=old_buttons)
    names = [c.state.name for c in p.cells if c.state]
    under = len(w.blocks["resources"].rows["mana"].custom) == 1
    click(p, 1)
    mana = s.view("resources")["mana"]["current"]
    s.undo()
    back, saved = s.view("resources")["mana"]["current"], s.profile("classic").get("quick_layout")
    put(p, 2, "command", "rest")
    return names, under, mana, back, saved, [c["kind"] for c in s.profile("classic")["quick_layout"] if c]


@S.case("migrate_many", "ten old buttons and eight cells: ten cells, nothing is lost; 26 old buttons: the most cells, 24",
        [(10, 10), (24, 24)])
def _():
    def add(n):
        def before(w):
            for i in range(n):
                w.session_settings("quick_add", button={"label": "B%d" % i, "action": {
                    "command": "adjust_value", "params": {"resource": "mana", "delta": 1}}})
        return before
    out = []
    for n in (10, 26):
        s, w, p = hero("many%d" % n, before=add(n))
        out.append((p.data["cells"], sum(1 for c in p.cells if c.state)))
    return out


@S.case("status", "a status cell: the catalog status starts, the cell is active; the second press ends it",
        (True, True, False, False))
def _():
    s, w, p = hero("status")
    put(p, 0, "status", "catalog:prone")
    click(p, 0)
    on = [x.active for x in s.character.statuses if x.source == "catalog:prone"], p.cells[0].state.active
    click(p, 0)
    off = [x.active for x in s.character.statuses if x.source == "catalog:prone"], p.cells[0].state.active
    return on[0] == [True], on[1], off[0] != [False], off[1]


@S.case("spell", "a spell cell casts through the core: one record cast_spell with its buff (package 75); mana goes down", (["cast_spell"], True, True))
def _():
    s, w, p = hero("spell")
    mana = s.view("resources")["mana"]["current"]
    n = len(s.character.log)
    put(p, 0, "spell", "mage_armor")
    click(p, 0)
    new = [e.command for e in s.character.log[n:]]
    return new, any(x.active for x in s.character.statuses if x.source == "spell:mage_armor"), s.view("resources")["mana"]["current"] < mana


@S.case("item", "a consumable cell: the quantity 2 in the corner; a press uses one: 1; at 0 the cell is dimmed and still pressed "
        "(the refusal is a message)", ("2", "1", ("0", True), True))
def _():
    s, w, p = hero("item")
    things(s)
    put(p, 0, "item", "potion")
    a = p.cells[0].state.count
    click(p, 0)
    b = p.cells[0].state.count
    click(p, 0)
    c = p.cells[0].state
    n = len(w.messages)
    click(p, 0)
    return a, b, (c.count, c.dim), len(w.messages) > n and p.cells[0].isEnabled()


@S.case("ability", "an ability with charges: 2 -> a press spends one: 1 and the cooldown 3 dims the cell (the hover says how "
        "long); two rounds later it still waits, after the third it is ready", ("2", ("1", True, True), True, False))
def _():
    s, w, p = hero("ability")
    things(s)
    put(p, 0, "ability", "breath")
    a = p.cells[0].state.count
    click(p, 0)
    c = p.cells[0].state
    got = c.count, c.dim, "3" in c.why and c.why in p.cells[0].toolTip()
    s.dispatch("tick")
    s.dispatch("tick")
    waits = p.cells[0].state.dim
    s.dispatch("tick")
    settle()
    return a, got, waits, p.cells[0].state.dim


@S.case("skill", "a skill and a base bonus: a press shows the hint with the bonus, nothing is rolled or changed; the corner has "
        "the bonus (Knowledge (magic) +6: package 61 by the sheet)", ("+6", True, True, 0))
def _():
    s, w, p = hero("skill")
    put(p, 0, "skill", "know_magic")
    put(p, 1, "bonus", "fort")
    n = len(s.character.log)
    click(p, 0)
    skill = "+6" in p.hint_text and "d20" in p.hint_text
    click(p, 1)
    fort = s.view("sources", number="fort")["total"]
    return p.cells[0].state.count, skill, str(abs(fort)) in p.hint_text, len(s.character.log) - n


# ------------------------------------------------------------------ the keys
@S.case("keys", "key 1 runs the first cell, 2 the second; Ctrl+1 the first cell of the second row; the corner names the key; a "
        "digit typed into a text field stays a digit, Ctrl+1 there runs nothing", ([7, 5, 4], ["1", "2", "Ctrl+1"], ("1", 4)))
def _():
    s, w, p = hero("keys", before=old_buttons)
    ids = [b["id"] for b in s.app.quick_buttons]
    layout = [{"kind": "macro", "id": ids[1]}, {"kind": "macro", "id": ids[1]}, {}, {}, {"kind": "macro", "id": ids[1]}]
    w.session_settings("profile_set", mode="classic", pid="default", quick_layout=layout, quick_columns=4)
    s.dispatch("set_value", resource="mana", value=9)
    w.setFocus()
    settle()
    out = []
    for key, mod in ((Qt.Key_1, Qt.NoModifier), (Qt.Key_2, Qt.NoModifier), (Qt.Key_1, CTRL)):
        QTest.keyClick(w, key, mod)
        out.append(s.view("resources")["mana"]["current"] + (0 if len(out) < 2 else 1))
    field = QLineEdit(w)
    field.show()
    field.setFocus()
    s.dispatch("set_value", resource="mana", value=4)
    QTest.keyClick(field, Qt.Key_1)
    QTest.keyClick(field, Qt.Key_1, CTRL)
    return out, [p.cells[i].key for i in (0, 1, 4)], (field.text(), s.view("resources")["mana"]["current"])


# ------------------------------------------------------------------ change, move, clear
@S.case("menu", "the right button on a filled cell: change, picture, move, clear; move = the two cells change places; an own "
        "picture is shown; an empty cell has only choose", (["change", "clear", "picture"], ["", "rest"], True, ["", ""], ["choose"]))
def _():
    s, w, p = hero("menu")
    put(p, 0, "command", "rest")
    acts = p.open_menu(0)
    keys = sorted(k for k in acts if not k.startswith("move:"))
    acts["move:1"].trigger()
    moved = [c.get("id", "") for c in p.data["layout"][:2]]
    w.answer_path = os.path.join(TMP, "pic.png")
    pm = QPixmap(32, 32)
    pm.fill(Qt.red)
    pm.save(w.answer_path)
    p.open_menu(1)["picture"].trigger()
    picture = bool(p.cells[1].state.picture)
    p.open_menu(1)["clear"].trigger()
    return keys, moved, picture, [c.get("id", "") for c in p.data["layout"][:2]], list(p.open_menu(0))


@S.case("gone", "a cell with a thing this character has not stays, dimmed; a press says so and changes nothing",
        (True, True, 0, True))
def _():
    s, w, p = hero("gone")
    w.session_settings("profile_set", mode="classic", pid="default", quick_layout=[
        {"kind": "item", "id": "nothing", "name": "Sword"}, {"kind": "spell", "id": "nothing", "name": "Fire"}])
    n, m = len(s.character.log), len(w.messages)
    click(p, 0)
    click(p, 1)
    return p.cells[0].state.gone, p.cells[1].state.dim, len(s.character.log) - n, len(w.messages) == m + 2


sys.exit(S.run())
