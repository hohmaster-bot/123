"""Package 87B B-1.8 (87A M6b), the wheel of the attacks through the window: the key is held by the real Holder, the mouse events are
those of Qt. Str 16 (+3): "Saw" 2d6+3, "Knife" 1d4+3. Run: python Wp_claude/tests/ui/test_p87w.py"""
import sys
import time

from dataclasses import replace

from _p87_kit import CENTRE, Key, fighter, kit, sw  # noqa: E402  (it puts the paths)
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

from PySide6.QtCore import QPoint, Qt  # noqa: E402

from wp.core.effects import Status  # noqa: E402
from wp.model.character import Maneuver, Special  # noqa: E402
from wp.ui import radial_window  # noqa: E402

S = Suite("test_p87w")
ORD, AIM = ("ordinary",), ("aimed",)
SPEED = 100                            # ms, the package; the best of the tries (other suites run beside)


def rolls(w):
    return [x.split(" ")[1].replace("cs>20", "") for x in w.clipboard.text.split("\n") if x]


def thrown(s):
    return [x.command for x in s.character.log]


BOTH_SAW = ["1d20+3", "1d20", "2d6+3"]


@S.case("hold", "held: +3 (the attack), the damage; the key up: exactly two throws, the wheel is gone",
        (["1d20+3", "1d20"], True, ["2d6+3"], ["use_attack", "throw_damage"], 2, True))
def _():
    s, w, _a, _b = fighter("hold")
    n = len(s.character.log)
    k = Key(w)
    k.click(*k.place(ORD, "Saw", sw.HIT))
    first, still = rolls(w), w.radial is k.m
    k.click(*k.place(ORD, "Saw", sw.HURT))
    k.up()
    return first, still, rolls(w), thrown(s)[n:], w.clipboard.count, w.radial is None


@S.case("both", "the big part of a cell: the attack and the damage in one copied text, one command, one undo gives it back",
        (BOTH_SAW, ["use_attack"], True))
def _():
    s, w, _a, _b = fighter("both")
    n, was = len(s.character.log), s.character
    k = Key(w)
    k.click(*k.place(ORD, "Saw"))
    k.up()
    did = thrown(s)[n:]
    s.undo()
    return rolls(w), did, replace(s.character, log=was.log, log_seq=was.log_seq) == was


@S.case("release", "no click: the key let go over a cell = its attack and damage, over a half = that half; over the middle nothing",
        (BOTH_SAW, ["2d6+3"], 0, 0))
def _():
    s, w, _a, _b = fighter("release")
    out = []
    for part in (sw.BOTH, sw.HURT):
        k = Key(w)
        time.sleep(0.3)
        k.go(*k.place(ORD, "Saw", part))
        k.up()
        out.append(rolls(w))
    for part in (sw.BOTH, sw.HURT):
        n = len(s.character.log)
        k = Key(w)
        time.sleep(0.3)
        k.go(*k.middle(part))
        k.up()
        out.append(len(s.character.log) - n)
    return tuple(out)


@S.case("middle", "at the start the ordinary attack with the first thing; then the last one; an undo brings the one before; the "
                  "last attack is repeated with ITS weapon although the wheel is turned to another",
        (("Saw", ORD), ("Knife", AIM), "Tail", ["1d20-8", "1d20cs>19"], ("Saw", ORD)))   # the third attack: 3 - 1 (aimed) - 10; lucky from 19
def _():
    s, w, _a, _b = fighter("middle")
    k = Key(w)
    said = lambda: (k.m.again[1].name, k.m.again[0].key)
    out = [said()]
    k.click(*k.middle(sw.HIT))
    k.click(*k.place(AIM, "Knife", sw.HIT))
    out.append(said())
    k.arm("Tail")
    out.append(k.m.arm.name)
    k.click(*k.middle(sw.HIT))
    out.append(rolls(w))
    k.m.cancel()
    s.undo(), s.undo()
    w.character_changed()
    k = Key(w)
    out.append(said())
    k.m.cancel()
    return tuple(out)


@S.case("arms", "the mouse wheel and the right button go through what is in use: right hand, left hand, tail, fist; free",
        (["Saw", "Knife", "Tail"], 4, "Knife", 0))
def _():
    s, w, _a, _b = fighter("arms")
    k, n = Key(w), len(s.character.log)
    names = [x.name for x in k.m.arms]
    k.click(*k.place(ORD, "Saw"), button=Qt.RightButton)
    out = names[:3], len(names), k.m.arm.name, len(s.character.log) - n
    k.m.cancel()
    return out


@S.case("double", "the cell of two weapons: both attacks at -6 / -10, both damages (the other hand half of Str), one action",
        (["1d20-3", "1d20", "1d20-7", "1d20", "2d6+3", "1d4+1"], ["use_attack"], 1))
def _():
    s, w, _a, _b = fighter("double")
    n, left = len(s.character.log), s.view("combat")["actions"]["current"]
    k = Key(w)
    k.click(*k.place(("double",), "Saw"))
    k.up()
    return rolls(w), thrown(s)[n:], left - s.view("combat")["actions"]["current"]


@S.case("changed", "the weapon of the last attack is put away: the middle has the first possible one; a new combat too",
        ("Knife", "Saw"))
def _():
    s, w, _a, b = fighter("changed")
    k = Key(w)
    k.click(*k.place(ORD, "Knife", sw.HIT))
    k.m.cancel()
    s.dispatch("end_combat"), s.dispatch("start_combat")
    s.plain_attack = None
    k = Key(w)
    fresh = k.m.again[1].name
    k.click(*k.middle(sw.HIT))
    k.m.cancel()
    assert s.dispatch("unequip_hands", iid=_a.iid).ok
    w.character_changed()
    k = Key(w)
    now = k.m.again[1].name
    k.m.cancel()
    return now, fresh


@S.case("boost", "an add-on: its circle is there only while its condition is met; a click throws the damage with it at once; it "
                 "stays switched off", (False, ["2d6+3+1d8"], False))
def _():
    s, w, _a, _b = fighter("boost", boost=True)
    k = Key(w)
    before = any(c.boosts for c in k.m.cells)
    k.m.cancel()
    s.dispatch("move"), s.dispatch("move")
    k = Key(w)
    k.click(*k.place(ORD, "Saw", sw.HIT))
    k.click(*k.place(ORD, "Saw", sw.HURT, 0))
    k.up()
    return before, rolls(w), next(x for x in s.character.statuses if x.sid == "scout").active


@S.case("boost-both", "a boost of the attack and of the damage: +5 = the attack with it, the middle part = both (the second attack: "
                      "3 + 2 - 5), the damage",
        (["1d20+5", "1d20"], ["1d20", "1d20", "2d6+3+2"], ["2d6+3+2"], (("hit", "both", "hurt"), "+5")))
def _():
    s, w, _a, _b = fighter("boostboth")
    enemy = Status("Enemy", sid="enemy", active=False, strike={"hit": 2, "flat": 2})
    s.character = replace(s.character, statuses=s.character.statuses + (enemy,))
    w.character_changed()
    k, out = Key(w), []
    cell = k.m.cells[k.cell(ORD)]
    shape = tuple(p for _n, p in sw.ring_parts(cell)), cell.boosts[0].hit
    for part in (sw.HIT, sw.BOTH, sw.HURT):
        k.click(*k.place(ORD, "Saw", part, 0))
        out.append(rolls(w))
    k.m.cancel()
    return tuple(out) + (shape,)


@S.case("paid", "a boost with one use thrown with the attack: spent by the same press; the damage thrown again has it no more",
        (["1d20+3", "1d20", "2d6+3+1d6"], 0, ["use_attack"], False))
def _():
    from wp.core.effects import Pool
    s, w, _a, _b = fighter("paid")
    once = Status("Once", sid="once", active=False, charges=Pool(1, 1), strike={"dice": "1d6"})
    s.character = replace(s.character, statuses=s.character.statuses + (once,))
    w.character_changed()
    k, n = Key(w), len(s.character.log)
    host = k.m._host()
    cell = k.m.cells[k.cell(ORD)]
    k.m._throw(host, cell, k.m.arm, sw.BOTH, cell.boosts[0])
    k.m.load()
    left = next(x for x in s.character.statuses if x.sid == "once").charges.current
    more = bool(k.m.cells[k.cell(ORD)].boosts)
    k.m.cancel()
    return rolls(w), left, thrown(s)[n:], more


@S.case("needs-pair", "a paired technique without its second weapon: grey, with a reason, a click changes nothing",
        (True, 0, True))
def _():
    s, w, a, _b = fighter("needspair")
    kind = next(x for x in s.character.items if x.iid == a).wkind if isinstance(a, str) else a.wkind
    s.character = replace(s.character, maneuvers=(Maneuver("two", "Two saws", special=Special(with_what="any",
                                                                                             pair_kinds=(kind or "any",))),))
    assert s.dispatch("unequip_hands", iid=_b if isinstance(_b, str) else _b.iid).ok
    w.character_changed()
    k, n = Key(w), len(s.character.log)
    cell = k.m.cells[k.cell(("special", "two"))]
    k.click(*k.place(("special", "two")))
    out = bool(cell.why), len(s.character.log) - n, w.radial is k.m
    k.m.cancel()
    return out


@S.case("targets", "a technique that asks for the targets: the wheel is gone before the question", (True, 3))
def _():
    s, w, _a, _b = fighter("targets", techniques=1)
    m = s.character.maneuvers[0]
    s.character = replace(s.character, maneuvers=(replace(m, special=replace(m.special, targets=True)),))
    w.character_changed()
    seen = []
    w.ask_int = lambda *_a, **_k: seen.append(w.radial is None) or 3
    k = Key(w)
    k.click(*k.place(("special", "t0"), "Saw", sw.HIT))
    return seen[0], rolls(w).count("1d20+3")


@S.case("groups", "a technique of a style that rolls the combat maneuver or nothing is in this wheel; the player's own one of no "
                  "group is among the usual maneuvers", (["trip", "words"], ["own"], ["use_maneuver"] * 2))
def _():
    from wp.app import radial_data as rd
    s, w, _a, _b = fighter("groups")
    ms = (Maneuver("trip", "Style trip", special=Special(with_what="any", roll="cmb", only_kinds=("saw", ""))),
          Maneuver("words", "Style words", special=Special(with_what="any", roll="none", damage_mode="none", only_kinds=("saw", ""))),
          Maneuver("own", "My trip", special=Special(with_what="any", roll="cmb")))
    s.character = replace(s.character, maneuvers=ms)
    w.character_changed()
    k, n = Key(w), len(s.character.log)
    here = [c.key[1] for page in k.m.pages for c in page if c.key[0] == "special"]
    there = [c["id"] for c in rd.maneuver_items(s, w.tr) if c["kind"] == "maneuver"]
    for mid in ("trip", "words"):
        k.click(*k.place(("special", mid)))
    k.m.cancel()
    return here, there, thrown(s)[n:]


@S.case("edge", "opened in the corner of the screen all of it is on the screen, nothing is lit before the mouse moves", (True, False))
def _():
    _s, w, _a, _b = fighter("edge")
    k = Key(w, at=QPoint(1, 1))
    c, far = k.m.centre, k.m.far()
    out = c.x() - far >= 0 and c.y() - far >= 0, k.m.lit()
    k.m.cancel()
    return out


@S.case("stars", "a marked technique stands first; the middle button takes it out of the wheel; 8 on a page, the last cell turns it, "
                 "after the last page the first",
        ("t5", 8, True, [8, 8, 2], 0))
def _():
    s, w, _a, _b = fighter("stars", techniques=12)
    s.dispatch("set_favorite", kind="maneuver", oid="t5", on=True)
    w.character_changed()
    k = Key(w)
    first, n = next(c for c in k.m.cells if c.key[0] == "special").key[1], len(k.m.cells)
    k.click(*k.place(("special", "t5"), "Saw"), button=Qt.MiddleButton)
    w.radial_ways["out"].trigger()
    k = Key(w)
    gone = all(x.key != ("special", "t5") for page in k.m.pages for x in page)
    sizes = [len(p) for p in k.m.pages]
    for _n in sizes:
        k.click(*sw.polar(100, (len(k.m.cells) - 1) * k.m.disc.step))
    out = first, n, gone, sizes, k.m.page
    k.m.cancel()
    return out


@S.case("repeat-off", "the tick \"repeat in the middle\" off: the middle only cancels", (True, None))
def _():
    s, w, _a, _b = fighter("repeatoff")
    k = Key(w)
    had = k.m.again is not None
    k.m.cancel()
    assert w.session_settings("menu_repeat", mid="attacks", on=False).ok
    k = Key(w)
    out = had, k.m.again
    k.m.cancel()
    return out


@S.case("others", "another wheel: off by default; on: the middle holds what was pressed last and a click presses it again",
        (True, "spend_action", 2))
def _():
    s, w, _a, _b = fighter("others")
    s.dispatch("restore_actions")
    items = [{"kind": "command", "id": "spend_action", "name": ""}, {"kind": "command", "id": "undo", "name": ""}]
    assert w.session_settings("menu_items", mid="actions", items=items).ok
    m = radial_window.open_menu(w, "actions", at=CENTRE)
    none = m.again is None
    m.cancel()
    assert w.session_settings("menu_repeat", mid="actions", on=True).ok
    left = s.view("combat")["actions"]["current"]
    m = radial_window.open_menu(w, "actions", at=CENTRE)
    m.choose(0)
    k = Key(w, mid="actions")
    cell = k.m.again[0]["id"]
    k.click(3, 5)
    k.up()
    return none, cell, left - s.view("combat")["actions"]["current"]


@S.case("size", "the size of the wheel in the settings: 70 and 150 % of 212 px", (148, 318))
def _():
    _s, w, _a, _b = fighter("size")
    out = []
    for n in (70, 150):
        w.set_setting("radial_size", n)
        k = Key(w)
        out.append(int(k.m.far()))
        k.m.cancel()
    return tuple(out)


@S.case("speed", "a full page and 4 things: open within 100 ms", (8, 4, True))
def _():
    s, w, _a, _b = fighter("speed", techniques=9, boost=True)
    s.dispatch("move"), s.dispatch("move")
    w.character_changed()
    kit.settle()
    took = []
    for _n in range(8):
        a = time.perf_counter()
        k = Key(w)
        k.m.repaint()
        took.append((time.perf_counter() - a) * 1000)
        shape = len(k.m.cells), len(k.m.arms)
        k.m.cancel()
    print("wheel opens in %.0f ms (best of 8)" % min(took), file=sys.stderr)
    return shape + (min(took) < SPEED,)


@S.case("letters", "the names of the wheel are 11-12 px at 100 %, smaller only in a wheel the player made smaller", (11, 9))
def _():
    from types import SimpleNamespace
    from wp.ui import strike_paint
    return tuple(strike_paint._least(SimpleNamespace(disc=SimpleNamespace(scale=x))) for x in (1.0, 0.7))


if __name__ == "__main__":
    sys.exit(S.run())
