"""Package 87A2 A through the window: one press of a secret pays, throws and puts its status on; the ticks of the next
spell; the marks; the given armor in words. Hero: Str 16 (+3), Dex 14 (+2), Int 14 (+2), level 1, 3 of 3 unstable energy.
Run: python Wp_claude/tests/ui/test_p87a2u.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.app import grade_words as gw  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.model.character import Ability, Spell  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui import run_action as act  # noqa: E402
from wp.ui.tab_class import class_lines  # noqa: E402
from test_p79be import strong, weapon  # noqa: E402

S = Suite("test_p87a2u")


def hero(tag, *aids, fight=True):
    s, w = strong(tag)
    weapon(s, w, "Saw", damage_medium="2d6")
    w.set_setting("roll_damage_way", "apart")
    ch = replace(s.character, class_id="", abilities=dict(s.character.abilities, int=Ability(base=14)), mana=Pool(9, 9), level=1)
    ch = ck.taken(ck.pack(ch, "otstupnik_1").state, *aids)
    s.character = replace(ch, mana=Pool(9, 9), pools=tuple(replace(p, current=3) if p.pid == "unstable" else p for p in ch.pools))
    if fight:
        assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    w.clipboard.text = ""
    return s, w


def press(s, w, fid, aid="pay"):
    hover = next(r[4] for r in s.reminders_view()["actives"] if r[:2] == (fid, aid))
    return act.use_active(w, rc._run(w), fid, aid, hover, "x")


def rolls(w):
    out = [x.split(" ")[1] for x in w.clipboard.text.split("\n") if x]
    w.clipboard.text = ""
    return out


def energy(s):
    return ck.pool(s.character, "unstable")[0]


def on(s):
    return [x.sid for x in s.character.statuses if x.active]


@S.case("sonic", "one press: 1 energy, the roll to hit and the lucky one; the damage 1d6+2 is a throw of its own; one undo",
        (["1d20cs>20+2", "1d20cs>20"], 2, ["1d6+2"], 3))
def _():
    s, w = hero("sonic", "otst_sonic")
    press(s, w, "otst_sonic")
    first, left = rolls(w), energy(s)
    rc.last_damage(w, rc._run(w))
    damage = rolls(w)
    s.undo()
    s.undo()
    return first, left, damage, energy(s)


@S.case("line", "no roll to hit: the damage goes with the press; the last attack stays what it was", (["1d6"], 1, True))
def _():
    s, w = hero("line", "otst_acid_line")
    press(s, w, "otst_acid_line")
    text = w.clipboard.text
    return rolls(w), energy(s), st.last(w.tr, s) is None and w.tr("throw.save.ref") in text


@S.case("strike", "the element is chosen; a miss: pressed again for no energy; the damage of that element ends the charge",
        (["1d20cs>20+3", "1d20cs>20"], ["otst_charged:cold"], 2, 2, ["2d6"], True, []))
def _():
    s, w = hero("hand", "otst_unstable_strike")
    w.answer_choice = "cold"
    press(s, w, "otst_unstable_strike")
    first, held, one = rolls(w), on(s), energy(s)
    press(s, w, "otst_unstable_strike")
    two = energy(s)
    w.clipboard.text = ""
    rc.last_damage(w, rc._run(w))
    return first, held, one, two, [w.clipboard.text.split(" ")[1]], w.tr("damage_type.cold") in w.clipboard.text, on(s)


@S.case("closed", "the question is closed: nothing is paid and nothing goes on", (3, [], ""))
def _():
    s, w = hero("closed", "otst_unstable_strike")
    w.answer_choice = ""
    press(s, w, "otst_unstable_strike")
    return energy(s), on(s), w.clipboard.text


@S.case("plain fight", "out of combat the throw is copied and the energy is paid all the same", (2, ["1d6+2"]))
def _():
    s, w = hero("calm", "otst_sonic", fight=False)
    press(s, w, "otst_sonic")
    w.clipboard.text = ""
    rc.last_damage(w, rc._run(w))
    return energy(s), rolls(w)


@S.case("tick", "crushing magic: a tick over the spells, paid by the cast, off after it", (3, True, 2, (), True))
def _():
    s, w = hero("tick", "otst_crushing")
    s.character = replace(s.character, spells=(Spell("ray", "Ray", circle=1),))
    press(s, w, "otst_crushing")
    before, ticked = energy(s), bool(s.cast_ticks)
    act.cast(w, s, w.tr, rc._run(w), "ray")
    return before, ticked, energy(s), s.cast_ticks, any(w.tr("cast_tick.dc", n="+2") in m for m in w.messages)


@S.case("filter", "the circle is asked, the energy comes back and is said", (2, True))
def _():
    s, w = hero("filter", "otst_filter")
    s.character = replace(s.character, pools=tuple(replace(p, current=0) if p.pid == "unstable" else p for p in s.character.pools))
    w.character_changed()
    w.answer_int = 4
    _r, text = press(s, w, "otst_filter")
    return energy(s), "2" in text


@S.case("words", "the grade says the talent it comes from; the class tab lists the marks", (True, True, True))
def _():
    s, w = hero("words", "otst_simplify", "otst_sonic", "otst_zone")
    grade = gw.of_command(w.tr, s.character, "buy_armor_grade")
    lines = "\n".join(class_lines(w.tr, s))
    return (w.tr("creation.armor_grade.light") in grade and s.character.feats[-3].title in grade,
            w.tr("does.throws") + ": " in lines, w.tr("does.text") + ": " in lines)


@S.case("fold", "1920x900 in combat: the reminders without room are one line with the arrow of a folded list, never a list of 0 px;"
        " a press opens it and the secret can be pressed", (True, False, True, True))
def _():
    _s, w = hero("fold", "otst_simplify", "otst_sonic", "otst_contact", fight=False)
    w.resize(1920, 900)                # package 96: the combat block is lower since 94B, at 1017 there is room again
    w.character_changed()
    kit.settle()
    assert w.session.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    b = w.blocks["reminders"]
    squeezed = b.height() < b.want_height(b.width())
    before = b.area.isVisible() and b.area.height() < 24
    b.head.click()
    kit.settle()
    row = next(iter(b.active_buttons.values()))
    return squeezed, before, b.area.isVisible(), row.visibleRegion().boundingRect().height() >= 24


if __name__ == "__main__":
    sys.exit(S.run())
