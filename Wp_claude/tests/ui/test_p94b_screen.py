"""Package 94B: the repaired main screen: the six kinds of buttons, nothing jumps, the row of the class, the modes
(the rest: test_p94b_parts.py). Expected numbers by hand from ux2 / ux4 / ux5. ASCII only.
Run: python Wp_claude/tests/ui/test_p94b_screen.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import class_row as cr  # noqa: E402
from wp.ui import ns_kit as nk  # noqa: E402
from wp.ui import ns_look as lk  # noqa: E402

S = Suite("test_p94b_screen")
MARK = "volsh_field_mark_transmutation"


def clem(**more):
    s, w = nsk.window("clementine", fight=True, **more)
    return s, w, w.blocks["combat"].attacks_block


def option(s, fid, n):
    f = next(f for f in s.character.feats if f.fid == fid)
    return s.dispatch("set_ability_choice", fid=fid, value=f.choice_options[n])


def named_ranger(foes=2, **more):
    s, w = nsk.window("full_ranger", fight=True, **more)
    for i, fid in enumerate(("reind_foe", "reind_second_foe")[:foes] + ("reind_land",)):
        assert option(s, fid, i + 3).ok
    nsk.settle(3)
    return s, w, w.blocks["combat"].attacks_block


def places(w):
    """Every button and frame of the middle and the header: its rectangle in the window."""
    out = {}
    for bid in ("ac", "params", "actions", "quick", "resources", "tabs", "attacks"):
        out[bid] = w.board.done["rects"][bid]
    a = w.blocks["combat"].attacks_block
    for key, x in list(a.mechs.items()) + list(a.techniques.items()):
        out[key] = nsk.rect_in(x, w).getRect()
    for key, d in a.widgets.items():
        for part in ("button", "damage", "hit"):
            out[key + (part,)] = nsk.rect_in(d[part], w).getRect()
    return out


# ---------------------------------------------------------------- the kinds
@S.case("looks", "ux5 K1: every button and every frame that throws has one of the six looks; three heroes", [])
def _():
    bad = []
    for hero in ("clementine", "full_ranger", "scout"):
        _s, w = nsk.window(hero, fight=True)
        for b in nsk.shown(w, nk.Button):
            if b.property("look") not in lk.LOOKS:
                bad.append((hero, b.text(), b.property("look")))
    return bad


@S.case("shapes", "ux5 K2: on and off of a lamp, a chosen part and a tab differ in the picture without colours", (True, True, True))
def _():
    _s, _w, a = clem()

    def grey(b):
        img = b.grab().toImage().convertToFormat(b.grab().toImage().Format.Format_Grayscale8)
        return bytes(img.constBits())
    off = grey(a.mechs["field"])
    a.mechs["overload"].plus.click()
    a.mechs["field"].click()
    nsk.settle(2)
    lamp = grey(a.mechs["field"]) != off
    p = a.strip_modes.parts
    one, two = grey(p["way:aimed"]), None
    a.pick("way:aimed")
    nsk.settle(2)
    two = grey(a.strip_modes.parts["way:aimed"])
    return lamp, one != two, grey(a.tabs["attacks"]) != grey(a.tabs["maneuvers"])


@S.case("still", "ux5 K10, ux4 tests: no rectangle moves with the modes, the lamps, the overload 0 / 4 / 17, a copied throw", [])
def _():
    out = []
    for size, scale in (((1366, 768), 1.0), ((1920, 1080), 1.25)):
        s, w, a = clem(size=size, scale=scale)
        s.dispatch("adjust_value", resource="overload", delta=1)
        nsk.settle(3)
        was = places(w)
        for name, do in (("overload 4", lambda: s.dispatch("adjust_value", resource="overload", delta=3)),
                         ("mark", lambda: a.mechs["field"].click()), ("overload 17", lambda: s.dispatch("adjust_value", resource="overload", delta=13)),
                         ("aimed", lambda: a.pick("way:aimed")), ("aggressive", lambda: a.pick("way:aggressive")),
                         ("usual", lambda: a.pick("attack")), ("overload 0", lambda: s.dispatch("adjust_value", resource="overload", delta=-17))):
            do()
            nsk.settle(3)
            now = places(w)
            out += [(size, scale, name, k) for k in was if now.get(k) != was[k]]
    return out


@S.case("copied", "ux2 R8: the message of a throw takes no height: the blocks stand as before", (True, True))
def _():
    _s, w, a = clem()
    was = dict(w.board.done["rects"])
    a.strike(next(r["id"] for r in a.rows if r["kind"] == "attack"))
    nsk.settle(4)
    return dict(w.board.done["rects"]) == was, bool(w.blocks["combat"].message.text())


# ---------------------------------------------------------------- the row of the class
@S.case("wizard-row", "ux4 V1.5: overload, the mark, the big ability of the school; the overload stands nowhere else", (["overload", "field", "volsh_school_transmutation_2:drop_mark"], False))
def _():
    s, w, a = clem()
    return [c.key for c in cr.cells(s, w.tr)], "overload:" in w.blocks["resources"].supply


@S.case("big", "ux4 V1.5: no mark = no press; the mark and overload 1 of 2 = a small window with 'anyway'; the press takes the mark, puts its status on, one undo", (False, True, (False, True), (True, False)))
def _():
    s, w, a = clem()
    key = "volsh_school_transmutation_2:drop_mark"
    dead = a.mechs[key].isEnabled()
    a.mechs["overload"].plus.click()
    a.mechs["field"].click()
    n, undo = nsk.settle(2), len(s._undo)
    a.mechs[key].click()
    asked = "anyway" in w.card.buttons and len(s._undo) == undo
    w.card.buttons["anyway"].click()
    on = lambda sid: any(x.sid == sid and x.active for x in s.character.statuses)
    after = on(MARK), on("volsh_unstoppable")
    s.undo()
    return dead, asked, after, (on(MARK), on("volsh_unstoppable"))


@S.case("one-step", "ux4 V1.3: three presses of an arrow within 1.5 s = one undo and one line of the log; there and back = nothing", ((1, 1, 3), (0, 0)))
def _():
    s, _w, a = clem()
    n, lines = len(s._undo), len(s.fight_lines())
    for _i in range(3):
        a.mechs["overload"].plus.click()
    one = len(s._undo) - n, len(s.fight_lines()) - lines, s.character.overload
    for _i in range(3):
        a.mechs["overload"].minus.click()
    return one, (len(s._undo) - n, s.character.overload)


@S.case("enemy", "ux4 V2: two names: the press goes - > first > second > -; only one at a time; each step the hover names the next", ([1, 1, 0], True))
def _():
    s, _w, a = named_ranger()
    out, tips = [], []
    for _i in range(3):
        tips.append(a.mechs["foe"].toolTip())
        a.mechs["foe"].click()
        out.append(sum(1 for x in s.character.statuses if x.active and x.sid in ("reind_foe", "reind_second_foe")))
    return out, len(set(tips)) == 3


@S.case("overload-place", "ux4 V1.6: a ranger of level 6 with no mana and no spell has no counter; with mana it stands on the left; mana gone in a fight = it stays", ("", "left", True, False))
def _():
    s, w = nsk.window("scout", fight=True)
    none = cr.overload_place(s)
    from dataclasses import replace
    from wp.core.damage import Pool
    s.character = replace(s.character, mana=Pool(3, 3), mana_enabled=True)
    s._changed(("all",), {})
    nsk.settle(3)
    left = cr.overload_place(s)
    s.character = replace(s.character, mana=Pool(0, 0))
    s._changed(("all",), {})
    nsk.settle(3)
    stays = "overload:" in w.blocks["resources"].supply
    assert s.dispatch("end_combat").ok
    nsk.settle(3)
    return none, left, stays, "overload:" in w.blocks["resources"].supply


@S.case("more", "ux4 V1.7: a cell put behind 'more' leaves the row and is remembered; there and back", (True, True, True))
def _():
    s, w, a = named_ranger()
    a.mechs["land"].asked.emit()
    w.card.buttons["more"].click()
    nsk.settle(2)
    from wp.ui import hero_memory as hm
    kept = list(hm.get(s, "screen_more"))
    gone = "land" not in a.mechs and "more" in a.mechs
    a.mechs["more"].click()
    inside = "land" in w.card.buttons
    return kept == ["land"], gone, inside


@S.case("kinds", "ux4 V1.10 (made up: no class has it yet): sneak 3d6: a lamp and a joined strip; on = the dice in every damage, 'gutting' to hit -2 with its words; one at a time, remembered, one undo",
        ((True, 0), (1, True, -2, True), (1, 1), 0))
def _():
    from wp.core.effects import Status
    s, _w, a = clem()
    names = (("sn1", "Sneak: Plain", {}), ("sn2", "Sneak: Gutting", {"hit": -2, "text": "bleeds"}), ("sn3", "Sneak: Open", {}))
    for sid, name, more in names:
        assert s.dispatch("add_status", status=Status(name, sid=sid, strike=dict({"addon": True, "dice": "3d6", "kind_of": "sneak"}, **more))).ok
    nsk.settle(3)
    rid = next(r["id"] for r in a.rows if r["kind"] == "attack")
    row = lambda: a.widgets[("attack", rid)]
    on = lambda: [x.sid for x in s.character.statuses if x.active and x.sid.startswith("sn")]
    hit = lambda: int(row()["hit"].text().replace("\u2212", "-"))
    usual, first = hit(), ("kinds:sneak" in a.mechs, len(on()))
    a.strip_kinds.parts["sn2"].click()
    nsk.settle(2)
    second = len(on()), "3d6" in row()["damage"].text(), hit() - usual, "bleeds" in row()["crit"].said
    n = len(s._undo)
    a.strip_kinds.parts["sn3"].click()
    third = len(on()), len(s._undo) - n
    a.mechs["kinds:sneak"].click()
    return first, second, third, len(on())


# ---------------------------------------------------------------- the modes and the weapons
@S.case("aimed", "ux5 K8: level 1: to hit -1, lucky 20 - 1 = 19+; the sign on every weapon; after the strike it is usual again", ((-1, "target"), True, "attack", ""))
def _():
    _s, _w, a = clem()
    r = next(r for r in a.rows if r["kind"] == "attack")
    usual = int(a.widgets[("attack", r["id"])]["hit"].text().replace("\u2212", "-"))
    a.pick("way:aimed")
    d = a.widgets[("attack", r["id"])]
    now = int(d["hit"].text().replace("\u2212", "-")) - usual, d["button"].mark
    words = "19+" in d["crit"].said
    a.strike(r["id"])
    return now, words, a.chosen, a.widgets[("attack", r["id"])]["button"].mark


@S.case("aggressive", "ux5 K8: the numbers do not change; the throw puts AC -2 on for 1 round", (True, "2" , -2))
def _():
    s, _w, a = clem()
    r = next(r for r in a.rows if r["kind"] == "attack")
    was = a.widgets[("attack", r["id"])]["hit"].text(), a.widgets[("attack", r["id"])]["damage"].text()
    a.pick("way:aggressive")
    d = a.widgets[("attack", r["id"])]
    same = (d["hit"].text(), d["damage"].text()) == was
    a.strike(r["id"])
    st = next(x for x in s.character.statuses if x.active and x.source == "way:aggressive")
    return same, "2" if "2" in d["crit"].said else d["crit"].said, sum(int(e.value) for e in st.effects if e.target == "ac")


@S.case("fold", "ux2 R7: the arrow unfolds the techniques under the weapon and the hero remembers it; no techniques = no arrow", (True, True, True, False))
def _():
    s, w = nsk.window("rn_warrior", fight=True)
    a = w.blocks["combat"].attacks_block
    r = next(r for r in a.rows if r["kind"] == "attack" and a.own_techniques(r["id"]))
    bare = next(r for r in a.rows if r["kind"] == "attack" and not a.own_techniques(r["id"]))
    shut = "fold" not in a.widgets[("attack", r["id"])]
    a.widgets[("attack", r["id"])]["drop"].click()
    nsk.settle(2)
    return shut, "fold" in a.widgets[("attack", r["id"])], bool(s.character.char_settings.get("screen_unfolded")), "drop" in a.widgets[("attack", bare["id"])]


@S.case("no-common", "ux2 R7: the common maneuvers are only on the tab of the techniques, ten of them, with the weapon that struck last", (0, 10, True))
def _():
    _s, _w, a = clem()
    on_attacks = sum(1 for k in a.techniques if k.startswith("std:"))
    rid = next(r["id"] for r in a.rows if r["kind"] == "attack")
    a.strike(rid)
    a.show_tab("maneuvers")
    return on_attacks, sum(1 for k in a.techniques if k.startswith("std:")), a.with_what == rid


if __name__ == "__main__":
    sys.exit(S.run())
