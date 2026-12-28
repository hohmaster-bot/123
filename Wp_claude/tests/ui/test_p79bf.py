"""Package 79b part F: the iteration of attacks. +0 / -5 / -10 / -20 and the last one stays (the owner, 2026-12-22),
the four buttons beside the attack list, the free attack on a reaction. Numbers by hand: Str 16 (+3), BAB 0.
Run: python Wp_claude/tests/ui/test_p79bf.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from wp.app import lite_data as ld  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.model import iterative as itv  # noqa: E402
from wp.model.character import Item  # noqa: E402
from wp.ui import radial_window  # noqa: E402

from _p75_kit import lite, settle  # noqa: E402
from test_p79be import Box, press, strong, weapon, widgets  # noqa: E402

S = Suite("test_p79bf")


def fighter(tag, **fields):
    s, w = strong(tag)
    it = weapon(s, w, "Saw", **fields)
    w.set_setting("roll_damage", False)
    return s, w, it


def combat(w):
    return w.blocks["combat"]


def start(s, w):
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()


def lit(w):
    return [b.isChecked() for b in combat(w).attack_list.series_buttons].index(True)


def texts(w):
    return tuple(b.text() for b in combat(w).attack_list.series_buttons)


def rid_of(w, it):
    return next(r["id"] for r in combat(w).attack_list.rows if r["kind"] == "attack" and r.get("weapon") == it.iid)


def line(number):
    return "/r 1d20cs>20%s \\ Saw: \u0430\u0442\u0430\u043a\u0430, \u043a\u0440\u0438\u0442 20 x2" % number


def reactions(s):
    return s.view("combat")["reactions"]["current"]


@S.case("five", "five attacks in combat: 0, -5, -10, -20, -20; the lit button goes with them",
        ((line("+3"), line("-2"), line("-7"), line("-17"), line("-17")), (0, 1, 2, 3, 3, 3)))
def _():
    s, w, it = fighter("f-five")
    start(s, w)
    out, marks = [], [lit(w)]
    for _i in range(5):
        out.append(press(w, it))
        marks.append(lit(w))
    return tuple(out), tuple(marks)


@S.case("hand", "a press sets the number by hand; undo and the journal; out of combat the roll takes it", (
        ("+0", "\u22125", "\u221210", "\u221220"), 2, line("-7"), "set_iterative_count", 0))
def _():
    s, w, it = fighter("f-hand")
    combat(w).attack_list.series_buttons[2].click()
    kit.settle()
    count, command = s.character.iterative_count, s.view("log")[-1].command
    text = press(w, it)
    assert s.undo().ok
    w.character_changed()
    kit.settle()
    return texts(w), count, text, command, s.character.iterative_count


@S.case("reset", "the zero initiative and the end of the combat start the series again", (2, 0, 1, 0))
def _():
    s, w, it = fighter("f-reset")
    start(s, w)
    press(w, it)
    press(w, it)
    two = lit(w)
    assert s.dispatch("tick").ok
    w.character_changed()
    kit.settle()
    after = lit(w)
    press(w, it)
    one = lit(w)
    assert s.dispatch("end_combat").ok
    w.character_changed()
    kit.settle()
    return two, after, one, lit(w)


@S.case("reduced", "an effect that makes the step smaller changes the buttons; a record's own step keeps the factors", (
        ("+0", "\u22123", "\u22126", "\u221212"), (0, -3, -6, -12, -12)))
def _():
    s, w, it = fighter("f-reduced")
    own = replace(next(iter(s.character.attacks), None) or _record(w, it), iterative_step=-3)
    steps = tuple(itv.penalty(s.character, own, count=n) for n in range(5))
    ring = Item("ring", "Ring", slot="fingers", equipped=True, effects_off=(Effect("iterative_penalty", 2),))
    assert s.dispatch("add_entry", collection="items", record=ring).ok
    w.character_changed()
    kit.settle()
    return texts(w), steps


def _record(w, it):
    from wp.model import records as rec
    return next(r for r in rec.visible(w.session.character) if r.item == it.iid)


@S.case("free", "a free attack between the first and the second: no penalty, a reaction, the second is still -5; undo", (
        line("+3"), line("+3"), (1, 0), line("-2"), 2, 1))
def _():
    s, w, it = fighter("f-free")
    start(s, w)
    first = press(w, it)
    combat(w).reaction_squares[0].click()
    combat(w).reaction_acts[rid_of(w, it)].trigger()
    kit.settle()
    free, after = w.clipboard.text, (s.character.iterative_count, reactions(s))
    second = press(w, it)
    count = s.character.iterative_count
    assert s.undo().ok and s.undo().ok                 # the second attack, then the free one
    return first, free, after, second, count, reactions(s)


@S.case("menu", "a free square offers to spend and a free attack of each weapon; spend does what it did", (
        True, "spend_reaction", 0))
def _():
    s, w, it = fighter("f-menu")
    start(s, w)
    combat(w).reaction_squares[0].click()
    acts = combat(w).reaction_acts
    have = {"spend", rid_of(w, it)} <= set(acts) and "Saw" in acts[rid_of(w, it)].text()
    acts["spend"].trigger()
    return have, s.view("log")[-1].command, reactions(s)


@S.case("unqualified", "a weapon the character is not qualified with is grey and the command refuses", (
        False, True, "free_attack_unqualified", 1, ""))
def _():
    s, w = strong("f-unq")
    hard = Item("hard", "Hard", kind="weapon", groups=("contact",), required_level=1, hands=1, damage_medium="1d6")
    assert s.dispatch("add_entry", collection="items", record=hard).ok
    assert s.dispatch("equip_hands", iid="hard").ok
    w.character_changed()
    kit.settle()
    rid = rid_of(w, hard)
    combat(w).reaction_squares[0].click()
    a = combat(w).reaction_acts[rid]
    r = s.dispatch("free_attack", rid=rid)
    return (a.isEnabled(), "\u043d\u0435\u0442" in a.text(), r.reason, reactions(s), w.clipboard.text)


@S.case("no-reaction", "no reaction left: refused, nothing copied", ("not_enough_reactions", ""))
def _():
    s, w, it = fighter("f-none")
    assert s.dispatch("spend_reaction").ok
    w.character_changed()
    kit.settle()
    r = s.dispatch("free_attack", rid=rid_of(w, it))
    return r.reason, w.clipboard.text


@S.case("cell", "the small menu of an attack cell has the free attack", (True, line("+3"), 0))
def _():
    s, w, it = fighter("f-cell")
    w.blocks["quick_access"].panel.put(0, {"kind": qc.ATTACK, "id": rid_of(w, it), "name": "Saw"})
    kit.settle()
    acts = w.blocks["quick_access"].panel.open_menu(0)
    have = {"copy", "free"} <= set(acts) and acts["free"].isEnabled()
    acts["free"].trigger()
    return have, w.clipboard.text, reactions(s)


@S.case("radial", "the right button on an attack of a radial menu: its small menu with the free attack", (
        True, True, line("+3")))
def _():
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    s, w, it = fighter("f-radial")
    mid = w.session_settings("menu_add", name="Rolls").info["id"]
    w.session_settings("menu_items", mid=mid, items=[{"kind": qc.ATTACK, "id": rid_of(w, it), "name": "Saw"}])
    menu = radial_window.open_menu(w, mid)
    a, b = _sector(menu)
    menu.start = QPointF(menu.centre)
    at = QPointF(menu.centre.x() + a, menu.centre.y() + b)
    menu.mouseReleaseEvent(QMouseEvent(QEvent.MouseButtonRelease, at, at, Qt.RightButton, Qt.NoButton, Qt.NoModifier))
    acts = w.radial_ways
    gone = w.radial is None
    acts["free"].trigger()
    return gone, {"attack", "copy", "free"} <= set(acts), w.clipboard.text


def _sector(menu):
    """A point of the first sector, from the centre."""
    from wp.app import radial as geo
    for dx, dy in ((0, -100), (100, 0), (0, 100), (-100, 0), (70, -70)):
        if geo.pick(dx, dy, menu.ring) == 0:
            return dx, dy
    raise AssertionError("no point of the first sector")


@S.case("lite", "the Lite page of the fight has the four buttons", (("+0", "\u22125", "\u221210", "\u221220"), 1))
def _():
    s, w, m = lite("f-lite")
    attacks = m.lite.ready(ld.ATTACKS).attack_list
    got = tuple(b.text() for b in attacks.series_buttons)
    attacks.series_buttons[1].click()
    settle()
    return got, s.character.iterative_count


@S.case("folded", "the folded list of a small window chooses the number too", (4, 3))
def _():
    s, w, it = fighter("f-folded")
    acts = combat(w).open_attacks()
    series = [k for k in acts if str(k).startswith("series:")]
    acts["series:3"].trigger()
    kit.settle()
    return len(series), s.character.iterative_count


if __name__ == "__main__":
    sys.exit(S.run())
