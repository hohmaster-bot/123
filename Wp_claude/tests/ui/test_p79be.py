"""Package 79b part E: copying a roll for Roll20. The exact texts of both formats (numbers by hand from RULES), the
attack button in and out of combat, maneuvers, skills, saves, cells, the settings, "copy the code" of every thing.
The clipboard is an object of the test. Run: python Wp_claude/tests/ui/test_p79be.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.app import roll_text as rt  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.app import lite_data as ld  # noqa: E402
from wp.ui import radial_window  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402

from _p75_kit import lite, settle  # noqa: E402
from test_p79ba import effect, hero, item, make, page  # noqa: E402

S = Suite("test_p79be")
TWO_PARTS = (("damage_parts", {"dice_count": "1", "die_size": "6", "damage_type": "fire"}),
             ("damage_parts", {"dice_count": "1", "die_size": "4", "damage_type": "cold"}))


class Box:
    """The clipboard of the test."""

    def __init__(self):
        self.text, self.count = "", 0

    def setText(self, text):
        self.text, self.count = text, self.count + 1


def strong(tag):
    """Str 16 (+3), Dex 14 (+2), no class: BAB 0."""
    s, w = hero(tag)
    ch = s.character
    s.new("Strong", replace(ch, abilities=dict(ch.abilities, str=replace(ch.abilities["str"], base=16))))
    w.clipboard = Box()
    w.set_setting("roll_damage_way", "together")           # these suites test the old way; the damage apart: test_p87ui
    w.character_changed()
    kit.settle()
    return s, w


def weapon(s, w, name, hand=True, rows=(), boxes=None, **fields):
    texts = dict({"name": name, "damage_medium": "1d6", "hands": "1", "dmg_type": "S", "attack_stat": "str",
                  "damage_stat": "str"}, **fields)
    make(w, "weapon", texts, rows=rows, boxes=boxes)
    it = item(s, name)
    if hand:
        assert s.dispatch("equip_hands", iid=it.iid).ok
    w.character_changed()
    kit.settle()
    return it


def attack_list(w):
    return w.blocks["combat"].attack_list


def widgets(w, it):
    al = attack_list(w)
    row = next(r for r in al.rows if r["kind"] == "attack" and r.get("weapon") == it.iid)
    return al.widgets[("attack", row["id"])]


def press(w, it, key="button"):
    widgets(w, it)[key].click()
    kit.settle()
    return w.clipboard.text


@S.case("plain", "the two lines of an attack with the present crit range and the total; the message says what", (
        "/r 1d20cs>19+3 \\ Saw: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 19-20 x2\n/r 2d6+3 \\ Saw: \u0443\u0440\u043e\u043d (\u0440\u0443\u0431\u044f\u0449\u0438\u0439)", "\u0421\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u043e: Saw 1d20+3"))
def _():
    s, w = strong("e-plain")
    it = weapon(s, w, "Saw", damage_medium="2d6", crit_range="19")
    return press(w, it), w.messages[-1]


@S.case("labels", "one line with the names of every part", (
        "**Strong** Saw [[1d20cs>19+3[\u0421\u0438\u043b] ]], \u043a\u0440\u0438\u0442 19-20 \u00d72, \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0438\u0435 +0, \u0443\u0440\u043e\u043d [[2d6+3[\u0421\u0438\u043b] ]] (\u0440\u0443\u0431\u044f\u0449\u0438\u0439)"))
def _():
    s, w = strong("e-labels")
    it = weapon(s, w, "Saw", damage_medium="2d6", crit_range="19")
    w.set_setting("roll_format", "labels")
    return press(w, it)


@S.case("penalty", "the penalty of the next attack is in the number: 3 - 5 = -2, never \"+-2\"", (
        "/r 1d20cs>20-2 \\ Saw: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 20 x2",
        "**Strong** Saw [[1d20+3[\u0421\u0438\u043b]-5[\u0441\u043b\u0435\u0434. \u0430\u0442\u0430\u043a\u0430] ]], \u043a\u0440\u0438\u0442 20 \u00d72, \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0438\u0435 +0"))
def _():
    s, w = strong("e-penalty")
    it = weapon(s, w, "Saw")
    assert s.dispatch("set_iterative_count", n=1).ok
    w.set_setting("roll_damage", False)
    w.character_changed()
    first = press(w, it)
    w.set_setting("roll_format", "labels")
    return first, press(w, it)


@S.case("two-types", "extra damage of two types: both dice in the formula, every type named", (
        "/r 2d6+3+1d6+1d4 \\ Saw: \u0443\u0440\u043e\u043d (\u0440\u0443\u0431\u044f\u0449\u0438\u0439 + \u043e\u0433\u043e\u043d\u044c + \u0445\u043e\u043b\u043e\u0434)",
        "**Strong** Saw, \u0443\u0440\u043e\u043d [[2d6+3[\u0421\u0438\u043b]+1d6[\u043e\u0433\u043e\u043d\u044c]+1d4[\u0445\u043e\u043b\u043e\u0434] ]] (\u0440\u0443\u0431\u044f\u0449\u0438\u0439)"))
def _():
    s, w = strong("e-types")
    it = weapon(s, w, "Saw", damage_medium="2d6", rows=TWO_PARTS)
    w.set_setting("roll_attack", False)
    first = press(w, it)
    w.set_setting("roll_format", "labels")
    return first, press(w, it)


@S.case("two-weapons", "two weapons: both hands in one text; -6 and -10 without the feat, the off hand adds half Str", (
        "/r 1d20cs>20-3 \\ Left: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 20 x2\n/r 1d6+3 \\ Left: \u0443\u0440\u043e\u043d (\u0440\u0443\u0431\u044f\u0449\u0438\u0439)\n"
        "/r 1d20cs>20-7 \\ Right: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 20 x2\n/r 1d6+1 \\ Right: \u0443\u0440\u043e\u043d (\u0440\u0443\u0431\u044f\u0449\u0438\u0439)"))
def _():
    s, w = strong("e-twf")
    left, right = weapon(s, w, "Left"), weapon(s, w, "Right")
    row = next(r for r in attack_list(w).rows if r.get("weapon") == left.iid)
    assert s.dispatch("set_twf", rid=row["id"], on=True).ok
    w.character_changed()
    kit.settle()
    return press(w, left)


@S.case("thrown", "a thrown weapon: Dex to hit, Str to damage", (
        "/r 1d20cs>20+2 \\ Knife: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 20 x2\n/r 1d4+3 \\ Knife: \u0443\u0440\u043e\u043d (\u043a\u043e\u043b\u044e\u0449\u0438\u0439)"))
def _():
    s, w = strong("e-thrown")
    it = weapon(s, w, "Knife", damage_medium="1d4", attack_kind="thrown", range_ft="20", dmg_type="P",
                attack_stat="dex")
    return press(w, it)


@S.case("lucky", "the lucky die is a line of its own without bonuses; a threshold of 14", (
        "/r 1d20cs>14 \\ Saw: \u0441\u0447\u0430\u0441\u0442\u043b\u0438\u0432\u0430\u044f \u0430\u0442\u0430\u043a\u0430 (14+)", "**Strong** Saw, \u0441\u0447\u0430\u0441\u0442\u043b\u0438\u0432\u0430\u044f 14+ [[1d20cs>14 ]]"))
def _():
    s, w = strong("e-lucky")
    it = weapon(s, w, "Saw")
    ring = Item("charm", "Charm", slot="fingers", equipped=True, effects_off=(Effect("lucky", 6),))      # lucky: 20 - 6 = 14
    assert s.dispatch("add_entry", collection="items", record=ring).ok
    w.character_changed()
    kit.settle()
    for key, on in (("roll_attack", False), ("roll_damage", False), ("roll_lucky", True)):
        w.set_setting(key, on)
    first = press(w, it)
    w.set_setting("roll_format", "labels")
    return first, press(w, it)


@S.case("crit18", "a crit range of 18-20 x3", "/r 1d20cs>18+3 \\ Saw: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 18-20 x3")
def _():
    s, w = strong("e-crit")
    it = weapon(s, w, "Saw", crit_range="18", crit_mult="3")
    w.set_setting("roll_damage", False)
    return press(w, it)


@S.case("brackets", "the signs Roll20 reads and line breaks are taken out of names", (
        "/r 1d20cs>20+3 \\ Saw old x y z: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 20 x2", "a b c"))
def _():
    s, w = strong("e-clean")
    it = weapon(s, w, "Saw [old] {x} | y @%&#? z")
    w.set_setting("roll_damage", False)
    return press(w, it), rt.clean("[a]\r\n\\b\tc")


@S.case("no-dice", "no dice: only the number; nothing at all: 0", ("3", "-1", "0"))
def _():
    s, w = strong("e-nodice")
    row = {"dice": "", "parts": (), "damage": 3}
    return (rt.damage_formula(w.tr, row), rt.damage_formula(w.tr, dict(row, damage=-1)),
            rt.damage_formula(w.tr, dict(row, damage=0)))


def numbers(tag):
    """A thing worn: -3 to the first skill of the list, +2 to fortitude."""
    s, w = strong(tag)
    sid = tl.skill_rows(s.view("skills"))[0][0]
    before = next(r[3] for r in tl.skill_rows(s.view("skills")) if r[0] == sid)
    fort = int(s.view("sources", number="fort")["total"])

    def boxes(d):
        effect(d, "@effects_off", "skill:" + sid, str(-3 - before))
        effect(d, "@effects_off", "save:fort", str(2 - fort))
    weapon(s, w, "Charm", hand=True, boxes=boxes)
    return s, w, sid


@S.case("skill", "a skill with a negative number, both formats", True)
def _():
    s, w, sid = numbers("e-skill")
    name = tl.skill_name(w.tr, sid)
    p = page(w, "skills")
    p.copy_buttons[sid].click()
    first = w.clipboard.text
    w.set_setting("roll_format", "labels")
    p.copy_buttons[sid].click()
    second = w.clipboard.text
    return (first == "/r 1d20-3 \\ %s" % name and second.startswith("**Strong** " + name + " [[1d20-3[") and "+-" not in second
            and w.messages[-1] == "\u0421\u043a\u043e\u043f\u0438\u0440\u043e\u0432\u0430\u043d\u043e: %s 1d20-3" % name)


@S.case("save", "a save by the right mouse button of its number", "/r 1d20+2 \\ \u0421\u0442\u043e\u0439\u043a\u043e\u0441\u0442\u044c")
def _():
    s, w, _sid = numbers("e-save")
    cell = next(b.cells["fort"] for b in w.blocks.values() if "fort" in getattr(b, "cells", {}))
    cell.roll_menu()
    cell.roll_actions["roll.copy"].trigger()
    return w.clipboard.text


@S.case("button-combat", "in combat one press copies and counts once; the copy sign does the same, the next is -5", True)
def _():
    s, w = strong("e-combat")
    it = weapon(s, w, "Saw")
    w.set_setting("roll_damage", False)
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    first = press(w, it)
    one = s.character.iterative_count, w.clipboard.count
    second = press(w, it, "copy")
    two = s.character.iterative_count, w.clipboard.count
    return (first.startswith("/r 1d20cs>20+3 ") and second.startswith("/r 1d20cs>20-2 ") and one == (1, 1)
            and two == (2, 2))


@S.case("button-peace", "out of combat both only copy: nothing is counted, nothing written to the journal", (0, 2, True))
def _():
    s, w = strong("e-peace")
    it = weapon(s, w, "Saw")
    lines = len(s.view("log"))
    press(w, it)
    press(w, it, "copy")
    return s.character.iterative_count, w.clipboard.count, len(s.view("log")) == lines


@S.case("button-off", "the setting off: the button only attacks, the copy sign still copies", (1, 0, 1))
def _():
    s, w = strong("e-off")
    it = weapon(s, w, "Saw")
    w.set_setting("roll_button_copies", False)
    press(w, it)
    one = s.character.iterative_count, w.clipboard.count
    assert s.dispatch("start_combat").ok
    w.character_changed()
    press(w, it, "copy")
    return one + (w.clipboard.count,)


@S.case("refused", "a weapon not in the hands: nothing is copied", ("", 0, False))
def _():
    s, w = strong("e-refused")
    it = weapon(s, w, "Saw", hand=False)
    rows = [r for r in attack_list(w).rows if r.get("weapon") == it.iid]
    rid = rows[0]["id"] if rows else "unknown"
    if rows:
        rc.copy_attack(w, w.blocks["combat"].run, rid)
    return w.clipboard.text, s.character.iterative_count, bool(rows and rows[0]["available"])


@S.case("cells", "a quick cell and a radial menu copy an attack and a skill", True)
def _():
    s, w = strong("e-cells")
    weapon(s, w, "Saw")
    row = next(r for r in attack_list(w).rows if r["kind"] == "attack" and r["available"] and r["name"] == "Saw")
    sid = tl.skill_rows(s.view("skills"))[0][0]
    panel = w.blocks["quick_access"].panel
    panel.put(0, {"kind": qc.ATTACK, "id": row["id"], "name": "Saw"})
    w.blocks["quick_access"].panel.put(1, {"kind": qc.SKILL, "id": sid, "name": sid})
    kit.settle()
    w.blocks["quick_access"].panel.press(0)
    first = w.clipboard.text
    w.blocks["quick_access"].panel.press(1)
    second = w.clipboard.text
    w.clipboard.text = ""
    menu = w.session_settings("menu_add", name="Rolls").info["id"]
    w.session_settings("menu_items", mid=menu, items=[{"kind": qc.ATTACK, "id": row["id"], "name": "Saw"}])
    radial_window.open_menu(w, menu).choose(0)
    kit.settle()
    return ("Saw: \u0430\u0442\u0430\u043a\u0430" in first and second.startswith("/r 1d20 \\ ") and "Saw: \u0430\u0442\u0430\u043a\u0430" in w.clipboard.text
            and s.character.iterative_count == 0)


@S.case("maneuver", "a maneuver copies the numbers of its row; its menu has the CMB roll", True)
def _():
    s, w = strong("e-maneuver")
    weapon(s, w, "Saw")
    r = s.dispatch("add_maneuver", name="Trip", required_tags=())
    assert r.ok, r
    w.character_changed()
    kit.settle()
    al = attack_list(w)
    row = next(x for x in al.rows if x["kind"] == "maneuver" and x["name"] == "Trip")
    ws = al.widgets[("maneuver", row["id"])]
    ws["copy"].click()
    first = w.clipboard.text
    ws["name"].roll_menu()
    ws["name"].roll_actions["roll.copy_cmb"].trigger()
    cmb = row["weapons"][0][3]
    return ("Trip (Saw): \u0430\u0442\u0430\u043a\u0430" in first and "/r 1d20cs>20+3 " in first
            and w.clipboard.text.split("\n")[0].startswith("/r 1d20%s \\ Trip (" % ("%+d" % cmb if cmb else ""))
            and w.clipboard.text.endswith(": CMB"))


@S.case("settings", "the box of Settings: the format, the button, the three ticks", (
        "labels", False, False, False, True))
def _():
    s, w = strong("e-settings")
    from wp.ui import page_window
    box = page_window.open_page(w, "settings").page.rolls
    i = box.format.findData("labels")
    box.format.setCurrentIndex(i)
    box.format.activated.emit(i)
    box.set_way("count")
    for key in ("roll_attack", "roll_damage", "roll_lucky"):
        box.checks[key].setChecked(key == "roll_lucky")
    return tuple(s.setting(k) for k in ("roll_format", "roll_button_copies", "roll_attack", "roll_damage", "roll_lucky"))


@S.case("lite", "the attack button of the Lite page of the fight copies too", True)
def _():
    s, w, m = lite("e-lite")
    w.clipboard = Box()
    attacks = m.lite.ready(ld.ATTACKS).attack_list
    row = next(r for r in attacks.rows if r["kind"] == "attack" and r["available"])
    attacks.widgets[("attack", row["id"])]["button"].click()
    settle()
    return w.clipboard.text.startswith("/r 1d20cs>") and s.character.iterative_count == 0


@S.case("codes", "play mode: a thing of the bag, the base, the pouch and the doll has Copy the code; another player gets "
                 "it with its picture", (True, True, "axe", "axe", True))
def _():
    s, w = strong("e-codes")
    make(w, "weapon", {"name": "Hatchet", "damage_medium": "1d6", "hands": "1", "icon": "axe"})
    assert s.dispatch("add_own_item", name="Altar", immaterial=True).ok
    assert s.dispatch("add_entry", collection="items",
                      record=Item("flask", "Flask", consumable=True, quantity=2, carried=True)).ok
    s.dispatch("move_item", iid="flask", place="pouch")      # a thing with a quantity may be in the pouch already
    w.character_changed()
    kit.settle()
    codes = {}
    for tab, iid in (("inventory", item(s, "Hatchet").iid), ("base", item(s, "Altar").iid), ("pouch", "flask")):
        p = page(w, tab)
        p.select([r[0] for r in p.rows].index(iid))
        codes[tab] = p.act("copy_code") if p.buttons["copy_code"].isEnabled() else None
    worn = item(s, "Hatchet")
    assert s.dispatch("equip_hands", iid=worn.iid).ok
    w.character_changed()
    kit.settle()
    card = page(w, "doll").open_card(item(s, "Hatchet"))
    s2, w2 = strong("e-codes2")
    got = []
    for code in (codes["inventory"], codes["base"], codes["pouch"]):
        w2.answer_text, w2.answer = code, True
        r = page(w2, "inventory").act("paste_code")
        got.append(r is not None and r.ok)
        kit.settle()
    theirs = item(s2, "Hatchet")
    from wp.app import icons as ic
    return (not s.editor_mode, all(got), theirs.icon, ic.thing(s2, theirs, s2.view("items")["gear"])[2:],
            "copy_code" in card.buttons)


if __name__ == "__main__":
    sys.exit(S.run())
