"""Package 83 C3 / C4: a special attack through the windows: the menu of an attack, the form, the line under the weapon,
a press, folding, the change in the list of maneuvers, the creation window, the form of a style.
Run: python Wp_claude/tests/ui/test_p83e.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import old_rolls  # noqa: E402,F401  the exact lines of the old look

import _p74_kit as kit  # noqa: E402

from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.model.special import of  # noqa: E402
from wp.ui import creation_specials  # noqa: E402
from wp.ui import creation_start  # noqa: E402

from test_p79be import attack_list, strong, weapon  # noqa: E402

S = Suite("test_p83e")


def made(tag):
    """A fighter with a sword in hand; the form opened by the right click on the attack, filled and accepted."""
    s, w = strong(tag)
    it = weapon(s, w, "Saw")
    al = attack_list(w)
    row = next(r for r in al.rows if r["kind"] == "attack" and r.get("weapon") == it.iid)
    button = al.widgets[("attack", row["id"])]["button"]
    button.roll_menu()
    button.roll_actions["special.form.new"].trigger()
    dlg = w.special_dialog
    dlg.name.setText("Peak")
    return s, w, it, dlg, row["id"]


def peak(s):
    return next(m for m in s.character.maneuvers if m.name == "Peak")


def shown(w, mid):
    return attack_list(w).widgets.get(("maneuver", mid))


@S.case("menu", "right click on an attack: the form with the weapon filled; the live line shows the copy", True)
def _():
    s, w, it, dlg, _rid = made("menu")
    dlg.fields.strikes.setValue(2)
    kit.settle()
    line = dlg.preview.text()
    dlg.accept()
    kit.settle()
    m = peak(s)
    return "Peak" in line and "2/2" in line and bool(m.required_tags) and of(m).strikes == 2 and shown(w, m.mid) is not None


@S.case("press", "the line under the weapon: a press copies, spends 1 action and moves the iteration", (True, 2, 1))
def _():
    s, w, it, dlg, _rid = made("press")
    dlg.accept()
    kit.settle()
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    shown(w, peak(s).mid)["name"].click()
    kit.settle()
    return "Peak (" in w.clipboard.text, actions_current(s.character), s.character.iterative_count


@S.case("extra", "an extra strike -5 as the second attack of the round: +3 - 5 (iteration) - 5 (its own) = -7", (
        True, True))
def _():
    s, w, it, dlg, _rid = made("extra")
    dlg.fields.extra_strikes.setValue(1)
    dlg.fields.extra_to_hit.setValue(-5)
    dlg.accept()
    kit.settle()
    assert s.dispatch("start_combat").ok
    w.character_changed()
    kit.settle()
    shown(w, peak(s).mid)["name"].click()
    kit.settle()
    first = "1d20cs>20-2 " in w.clipboard.text
    shown(w, peak(s).mid)["name"].click()
    kit.settle()
    return first, "1d20cs>20-7 " in w.clipboard.text


@S.case("short", "no balance for it: grey, the reason in words", (False, True))
def _():
    s, w, it, dlg, _rid = made("short")
    dlg.fields.balance.setValue(99)
    dlg.accept()
    kit.settle()
    ws = shown(w, peak(s).mid)
    return ws["name"].isEnabled(), "reason" in ws and bool(ws["reason"].text())


@S.case("fold", "\"Special: 1\" folds the lines of a weapon; the choice stays", (True, False, 1, True))
def _():
    s, w, it, dlg, rid = made("fold")
    dlg.accept()
    kit.settle()
    mid = peak(s).mid
    there = shown(w, mid) is not None
    attack_list(w).widgets[("attack", rid)]["fold"].click()
    kit.settle()
    gone, kept = shown(w, mid) is not None, len(s.setting("special_folded"))
    attack_list(w).widgets[("attack", rid)]["fold"].click()
    kit.settle()
    return there, gone, kept, shown(w, mid) is not None


@S.case("change", "the list of maneuvers: the same window; only what was touched changes", ("Sharp", 2, True))
def _():
    s, w, it, dlg, _rid = made("change")
    dlg.fields.balance.setValue(2)
    dlg.accept()
    kit.settle()
    from wp.ui import special_dialog
    before = peak(s)
    dlg = special_dialog.open_special(w, before.mid)
    dlg.fields.text.setPlainText("Sharp")
    dlg.accept()
    kit.settle()
    after = peak(s)
    return after.description, after.cost_balance, after.required_tags == before.required_tags


@S.case("creation", "the creation window: an own special attack is a choice of the draft, changed and removed", (
        ["add_maneuver"], True, 3, 0))
def _():
    s, w = strong("creation")
    win = creation_start.new_character(w)
    win.show()
    kit.settle()
    dlg = creation_specials.open_form(win)
    dlg.name.setText("Peak")
    dlg.accept()
    kit.settle()
    steps = [x["cmd"] for x in win.session.draft["steps"]]
    have = any(m.name == "Peak" for m in win.session.character.maneuvers)
    dlg = creation_specials.open_form(win, win.session.draft["steps"][0])
    dlg.fields.strikes.setValue(3)
    dlg.accept()
    kit.settle()
    strikes = of(next(m for m in win.session.character.maneuvers if m.name == "Peak")).strikes
    win.session.remove(win.session.draft["steps"][0]["key"])
    left = len(win.session.character.maneuvers)
    win.close()
    return steps, have, strikes, left


if __name__ == "__main__":
    sys.exit(S.run())
