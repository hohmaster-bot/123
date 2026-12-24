"""Package 87A M6b, the wheel of the attacks through the window: the key is held by the real Holder, the mouse events are
those of Qt. Str 16 (+3): "Saw" 2d6+3, "Knife" 1d4+3. Run: python Wp_claude/tests/ui/test_p87w.py"""
import sys
import time

from _p87_kit import CENTRE, Key, fighter, kit, sw  # noqa: E402  (it puts the paths)
from _runner import Suite  # noqa: E402

from PySide6.QtCore import QPoint, Qt  # noqa: E402

from wp.ui import radial_window  # noqa: E402

S = Suite("test_p87w")
ORD, AIM = ("ordinary",), ("aimed",)
SPEED = 100                            # ms, the package; the best of the tries (other suites run beside)


def rolls(w):
    return [x.split(" ")[1].replace("cs>20", "") for x in w.clipboard.text.split("\n") if x]


def thrown(s):
    return [x.command for x in s.character.log]


@S.case("hold", "held: the circle +3 (the attack), the circle of the damage; the key up: exactly two throws, the wheel is gone",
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


@S.case("release", "no click: the key let go over a weapon = its attack; over the middle or its circle = nothing",
        (["1d20+3", "1d20"], 0, 0))
def _():
    s, w, _a, _b = fighter("release")
    out = []
    k = Key(w)
    time.sleep(0.3)
    k.go(*k.place(ORD, "Saw"))
    k.up()
    out.append(rolls(w))
    for part in ("", sw.HURT):
        n = len(s.character.log)
        k = Key(w)
        time.sleep(0.3)
        k.go(*(k.middle(part) if part else (0, 20)))
        k.up()
        out.append(len(s.character.log) - n)
    return tuple(out)


@S.case("middle", "at the start of a combat the ordinary attack with the main weapon; then the last one; an undo brings the one "
                  "before", (("Saw", ORD), ("Knife", AIM), ("Saw", ORD)))
def _():
    s, w, _a, _b = fighter("middle")
    k = Key(w)
    said = lambda: (k.m.again[1].name, k.m.again[0].key)
    out = [said()]
    k.click(*k.middle(sw.HIT))
    k.click(*k.place(AIM, "Knife", sw.HIT))
    out.append(said())
    k.m.cancel()
    s.undo()
    w.character_changed()
    k = Key(w)
    out.append(said())
    k.m.cancel()
    return tuple(out)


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
    before = any(x.boosts for g in k.m.kinds for x in g.weapons)
    k.m.cancel()
    s.dispatch("move"), s.dispatch("move")
    k = Key(w)
    k.click(*k.place(ORD, "Saw", sw.HIT))
    k.click(*k.middle(sw.BOOST + "scout"))
    k.up()
    return before, rolls(w), next(x for x in s.character.statuses if x.sid == "scout").active


@S.case("together", "damage with the attack: the circle +3 is still the attack only, beside it = attack and damage",
        (["1d20+3", "1d20"], ["1d20-2", "2d6+3"]))
def _():
    s, w, _a, _b = fighter("together")
    w.set_setting("roll_damage_way", "together")
    k = Key(w)
    k.click(*k.place(ORD, "Saw", sw.HIT))
    first = rolls(w)
    k.click(*k.place(ORD, "Saw"))
    k.up()
    return first, rolls(w)


@S.case("no-weapon", "a technique of a weapon that is not in the hands: grey, with a reason, a click changes nothing",
        (True, True, 0, True))
def _():
    from dataclasses import replace
    from wp.model.character import Maneuver, Special
    s, w, _a, _b = fighter("noweapon")
    s.character = replace(s.character, maneuvers=(Maneuver("bow", "Volley", special=Special(only_kinds=("longbow",))),))
    w.character_changed()
    k, n = Key(w), len(s.character.log)
    i = k.kind(("special", "bow"))
    kind = k.m.kinds[i]
    k.click(*sw.polar(75, i * k.m.disc.step))
    out = kind.dim, bool(kind.why), len(s.character.log) - n, w.radial is k.m
    k.m.cancel()
    return out


@S.case("targets", "a technique that asks for the targets: the wheel is gone before the question", (True, 3))
def _():
    from dataclasses import replace
    s, w, _a, _b = fighter("targets", techniques=1)
    m = s.character.maneuvers[0]
    s.character = replace(s.character, maneuvers=(replace(m, special=replace(m.special, targets=True)),))
    w.character_changed()
    seen = []
    w.ask_int = lambda *_a, **_k: seen.append(w.radial is None) or 3
    k = Key(w)
    k.click(*k.place(("special", "t0"), "Saw", sw.HIT))
    return seen[0], rolls(w).count("1d20+3")


@S.case("edge", "opened in the corner of the screen all of it is on the screen, nothing is lit before the mouse moves", (True, False))
def _():
    _s, w, _a, _b = fighter("edge")
    k = Key(w, at=QPoint(1, 1))
    c, far = k.m.centre, k.m.far()
    out = c.x() - far >= 0 and c.y() - far >= 0, k.m.lit()
    k.m.cancel()
    return out


@S.case("stars", "a marked technique stands first; the right button takes it out of the wheel; the first page has 12",
        ("t5", 12, True))
def _():
    s, w, _a, _b = fighter("stars", techniques=12)
    s.dispatch("set_favorite", kind="maneuver", oid="t5", on=True)
    w.character_changed()
    k = Key(w)
    first, n = k.m.kinds[3].key[1], len(k.m.kinds)
    k.click(*k.place(("special", "t5"), "Saw"), button=Qt.RightButton)
    w.radial_ways["out"].trigger()
    k = Key(w)
    gone = all(x.key != ("special", "t5") for x in k.m.kinds)
    k.m.cancel()
    return first, n, gone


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


@S.case("size", "the size of the wheel in the settings: 70 and 150 % of 215 px", (150, 322))
def _():
    _s, w, _a, _b = fighter("size")
    out = []
    for n in (70, 150):
        w.set_setting("radial_size", n)
        k = Key(w)
        out.append(int(k.m.far()))
        k.m.cancel()
    return tuple(out)


@S.case("speed", "12 kinds and 4 weapons: open within 100 ms", (12, 4, True))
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
        shape = len(k.m.kinds), len(k.m.kinds[0].weapons)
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
