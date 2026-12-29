"""Package 79 A: the radial menus as data: the shipped menus and their keys, what each source holds now, the new kinds of a
quick cell (page, attack, maneuver, stance) pressed by the ONE press of the quick panel, a key shared by a short action and a
menu. Run: python Wp_claude/tests/ui/test_p79c.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p74_kit as kit  # noqa: E402

from wp.app import key_table as kt  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import quick_more as qm  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402
from wp.model.character import Feat, Maneuver  # noqa: E402
from wp.ui import quick_run  # noqa: E402

S = Suite("test_p79c")


def window(tag, **kw):
    got = kit.hero(tag, **kw)
    return got[0], got[1]


def put(w, *cells):
    """The cells into the quick panel of the window; the panel widget."""
    panel = w.blocks["quick_access"].panel
    for i, c in enumerate(cells):
        panel.put(i, c)
    kit.settle()
    return w.blocks["quick_access"].panel


def cell(kind, oid):
    return {"kind": kind, "id": oid, "name": oid}


def ids(items):
    return [x["id"] for x in items]


def last(s):
    """The last journal line: the command, what it was given, what it did."""
    e = s.view("log")[-1]
    return e.command, dict(e.params), dict(e.result)


def add_maneuvers(s, w, favorite=""):
    from dataclasses import replace
    from wp.model.maneuver_records import Special
    ch = s.character
    rolls = Special(roll="cmb")        # package 83 F: only a maneuver that rolls the CMB or nothing is a sector of F4
    new = (Maneuver(mid="trip_x", name="Trip", required_tags=(), special=rolls),
           Maneuver(mid="push_x", name="Push", required_tags=(), special=rolls))
    s.character = replace(ch, maneuvers=ch.maneuvers + new)
    if favorite:
        assert s.dispatch("set_favorite", kind="maneuver", oid=favorite, on=True).ok
    kit.settle()


@S.case("shipped", "ten menus (packages 81, 96): Pages F1, Attacks F2, Actions F3 with its five commands, ... Stances F6",
        (("pages", "F1", "pages"), ("attacks", "F2", "attacks"), ("actions", "F3", "list"), ("maneuvers", "F4", "maneuvers"),
         ("spells", "F5", "spells"), ("stances", "F6", "stances"), ("skills", "F8", "skills"),
         ("creature_1", "F9", "creature"), ("creature_2", "F10", "creature"), ("creature_3", "Shift+F9", "creature"),
         ["take_damage", "heal", "rest", "combat", "zero"], True))
def _():
    s, w = window("shipped")
    got = tuple((m["id"], kt.key_of(s, "menu:" + m["id"]), m["source"]) for m in rm.menus(s))
    actions = ids(rm.items(s, w.tr, rm.menu(s, "actions")))
    names = [rm.menu_name(w.tr, m) for m in rm.menus(s)]
    return got + (actions, names == [w.tr("menu.name." + i) for i in ("pages", "attacks", "actions", "maneuvers", "spells", "stances", "skills", "creature_1", "creature_2", "creature_3")])


@S.case("pages-source", "Lite: the pages of Lite (the fourth one for a character with spells); the full window: its tabs "
        "in their order (package 80)", (["combat", "skills", "doll", "spells"], ["tab:skills", "tab:doll"]))
def _():
    s, w = window("pages")
    m = rm.menu(s, "pages")
    return ids(rm.items(s, w.tr, m, lite=True)), ids(rm.items(s, w.tr, m, lite=False, tabs=("skills", "doll")))


@S.case("attacks-source", "the attacks menu = every attack row of the attack list (not the maneuvers, not the off hand)", True)
def _():
    s, w = window("attacks")
    got = ids(rm.items(s, w.tr, rm.menu(s, "attacks")))
    w.blocks["combat"].refresh(s)
    shown = [r["id"] for r in w.blocks["combat"].attack_list.rows if r["kind"] == "attack"]
    return bool(got) and got == shown


@S.case("maneuvers-source", "F4 (package 83 F2): own ones first, the marked before the rest, then the ten", (
        ["trip_x", "push_x", "trip"], ["push_x", "trip_x", "trip"], 12))
def _():
    s, w = window("maneuvers")
    add_maneuvers(s, w)
    m = {"id": "m", "name": "", "source": "maneuvers", "items": []}
    every = ids(rm.items(s, w.tr, m))[:3]
    assert s.dispatch("set_favorite", kind="maneuver", oid="push_x", on=True).ok
    marked = ids(rm.items(s, w.tr, m))
    return every, marked[:3], len(marked)


@S.case("maneuver-star", "the star of a maneuver row marks it for the menu", True)
def _():
    s, w = window("star")
    add_maneuvers(s, w)
    block = w.blocks["combat"]
    block.refresh(s)
    block.attack_list.widgets[("maneuver", "trip_x")]["star"].click()
    kit.settle()
    block.refresh(s)
    on = block.attack_list.widgets[("maneuver", "trip_x")]["star"].isChecked()
    return on and qm.is_favorite(s, "trip_x")


@S.case("press-attack", "an attack cell and the button of the attack row write the same journal line", True)
def _():
    s, w = window("press_attack")
    assert s.dispatch("start_combat").ok        # package 79b: out of combat the button only copies the roll
    rid = next(r["id"] for r in qm.attacks(s) if r["available"])
    block = w.blocks["combat"]
    block.refresh(s)
    block.attack_list.widgets[("attack", rid)]["button"].click()
    by_button = last(s), s.character.iterative_count
    assert s.undo().ok
    panel = put(w, cell(qc.ATTACK, rid))
    panel.press(0)
    return by_button == (last(s), s.character.iterative_count) and by_button[0][0] == "use_attack"


@S.case("press-page", "a page cell in the full window selects its tab; a page without a tab says so",
        ("skills", True))
def _():
    s, w = window("press_page")
    panel = put(w, cell(qc.PAGE, "skills"), cell(qc.PAGE, "combat"))
    panel.press(0)
    kit.settle()
    tab = w.blocks["tabs"].tab
    panel = put(w)
    panel.press(1)
    return tab, w.tr("quick.no_tab") in w.messages


@S.case("press-maneuver", "a maneuver cell shows its numbers and spends nothing", (True, True))
def _():
    s, w = window("press_maneuver")
    add_maneuvers(s, w)
    before = s.character
    panel = put(w, cell(qc.MANEUVER, "trip_x"))
    panel.press(0)
    return "Trip" in panel.hint_text, s.character is before


@S.case("press-stance", "a stance cell chooses the stance, one more press drops it", ("stance_x", True, None))
def _():
    from dataclasses import replace
    s, w = window("press_stance")
    s.character = replace(s.character, feats=s.character.feats + (Feat(fid="stance_x", title="Crane", is_stance=True),))
    panel = put(w, cell(qc.STANCE, "stance_x"))
    panel.press(0)
    kit.settle()
    on, lit = s.character.active_stance, panel.cells[0].state.active
    panel.press(0)
    return on, lit, s.character.active_stance


@S.case("chooser-kinds", "the chooser offers the four new kinds with their rows", (True, True, True))
def _():
    s, w = window("kinds")
    add_maneuvers(s, w)
    pages = [r[0] for r in qc.choices(s, w.tr, qc.PAGE)]
    attacks = [r[0] for r in qc.choices(s, w.tr, qc.ATTACK)]
    moves = [r[0] for r in qc.choices(s, w.tr, qc.MANEUVER)]
    return pages == ["combat", "skills", "doll", "spells"], bool(attacks), "trip_x" in moves


@S.case("keys-pair", "F2 = the combat page and the attacks menu: no warning, both wanted; two menus on one key warn and the "
        "first works", (None, None, "F2", "F2", True, False))
def _():
    s, w = window("keys")
    short, held = kt.double(s, "page:combat"), kt.double(s, "menu:attacks")
    wanted = kt.wanted(s, on=True, folded=False)
    pair = wanted.get("page:combat"), wanted.get("menu:attacks")
    w.session_settings("key_set", action="menu:actions", key="F1")
    second = kt.double(s, "menu:actions")
    both = kt.wanted(s, on=True, folded=False)
    return (short, held) + pair + (second == ("menu:pages", True), "menu:actions" in both)


@S.case("folded", "folded Lite gives the keys of the menus back", False)
def _():
    s, w = window("folded")
    return any(kt.is_menu(a) for a in kt.wanted(s, on=True, folded=True))


@S.case("commands", "add, rename, source, items, move, delete and reset; the ids are never shared; a deleted menu loses its key",
        ("menu_", "Spells", "list", ["command"], 0, "", 10, "F1"))
def _():
    s, w = window("commands")
    r = w.session_settings("menu_add", name="Spells")
    mid = r.info["id"]
    w.session_settings("menu_items", mid=mid, items=[cell("command", "heal")])
    w.session_settings("key_set", action="menu:" + mid, key="F9")
    m = rm.menu(s, mid)
    w.session_settings("menu_move", mid=mid, step=-10)
    at = [x["id"] for x in rm.menus(s)].index(mid)
    w.session_settings("menu_delete", mid=mid)
    gone = kt.key_of(s, "menu:" + mid)
    w.session_settings("menu_rename", mid="pages", name="Mine")
    w.session_settings("key_set", action="menu:pages", key="F8")
    w.session_settings("menus_reset")
    return (mid[:5], m["name"], m["source"], [x["kind"] for x in m["items"]], at, gone, len(rm.menus(s)),
            kt.key_of(s, "menu:pages"))


@S.case("per-character", "the menus stay with the character, like the cells of the quick panel: a new one has the shipped",
        (11, 10, 11))
def _():
    s, w = window("per")
    w.session_settings("menu_add", name="Mine")
    mine = len(rm.menus(s))
    assert s.new_player("Second")
    kit.settle()
    other = len(rm.menus(s))
    w.files.open_name("clementine")
    kit.settle()
    return mine, other, len(rm.menus(s))


if __name__ == "__main__":
    sys.exit(S.run())
