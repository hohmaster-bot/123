"""Package 83 part E through the window: the two ways in the menu of an attack, the folded ten maneuvers, "with a weapon"
by the right button, the quick panel. Numbers by hand: Str 16, BAB 0, no mastery: the CMB of the character is 3; a
weapon of no group gives no mastery bonus and needs no level. Run: python Wp_claude/tests/ui/test_p83h.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.i18n import i18n  # noqa: E402

from test_p79be import attack_list, strong, weapon, widgets  # noqa: E402

S = Suite("test_p83h")


def entries(button):
    button.roll_menu()
    return button.roll_actions


def fight(tag):
    s, w = strong(tag)
    it = weapon(s, w, "Blade")
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    return s, w, it


@S.case("ways", "the right button of an attack offers the aimed and the aggressive attack", (True, True))
def _():
    s, w, it = fight("p83h_a")
    found = entries(widgets(w, it)["button"])
    return "way.aimed" in found, "way.aggressive" in found


@S.case("aimed", "the aimed attack of level 1: 1 less to hit; one action; the journal of one press", (
        "+2", -1, True))
def _():
    s, w, it = fight("p83h_b")
    before = s.view("combat")["actions"]["current"]
    entries(widgets(w, it)["button"])["way.aimed"].trigger()
    kit.settle()
    text = w.clipboard.text
    return "+2" if "1d20cs>20+2 " in text and "cs>19" in text else text, s.view("combat")["actions"]["current"] - before, i18n.t("way.aimed") in text


@S.case("aggressive", "the aggressive attack puts its status and says the two raises", (True, -2, 1))
def _():
    s, w, it = fight("p83h_c")
    entries(widgets(w, it)["button"])["way.aggressive"].trigger()
    kit.settle()
    found = [x for x in s.character.statuses if x.source == "way:aggressive"]
    return i18n.t("way.aggressive.text") in w.clipboard.text, found[0].effects[0].value, len(found)


@S.case("folded", "the ten are folded; opened: ten rows, the press copies the number without a weapon", (
        False, 10, True, -1))
def _():
    s, w, it = fight("p83h_d")
    al = attack_list(w)
    shut = ("standard", "trip") in al.widgets
    al.widgets[("standard", "")]["fold"].click()
    kit.settle()
    n = sum(1 for k in al.widgets if k[0] == "standard" and k[1])
    before = s.view("combat")["actions"]["current"]
    al.widgets[("standard", "trip")]["name"].click()
    kit.settle()
    return (shut, n, "1d20+3 " in w.clipboard.text and i18n.t("std.maneuver.trip") in w.clipboard.text,
            s.view("combat")["actions"]["current"] - before)


@S.case("with", "the right button of a maneuver: with the weapon in hands, with the fist", (2, True))
def _():
    s, w, it = fight("p83h_e")
    al = attack_list(w)
    if ("standard", "trip") not in al.widgets:
        al.widgets[("standard", "")]["fold"].click()
        kit.settle()
    found = entries(al.widgets[("standard", "trip")]["name"])
    with_keys = [k for k in found if k.startswith("with:")]
    found[with_keys[0]].trigger()
    kit.settle()
    return len(with_keys), "(Blade)" in w.clipboard.text


@S.case("quick", "the quick panel can hold one of the ten", ("\u041f\u043e\u0434\u0441\u0435\u0447\u043a\u0430", "+3"))
def _():
    s, w = strong("p83h_f")
    tr = lambda k, **kw: i18n.t(k, **kw)
    st = qc.state(s, tr, "ru", {"kind": "standard", "id": "trip", "name": ""})
    return st.name, st.count


if __name__ == "__main__":
    sys.exit(S.run())
