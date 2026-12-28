"""Package 93 4.2, 4.3 (RULES/combat.md "Empty-hand parry", RULES/resources.md "Comfort per fight"): a parry with a weapon goes into the
weapon, from the menu of the combat; the end of a combat says the morale and the OT of this fight. Numbers by hand.
Run: python Wp_claude/tests/ui/test_p93_fight.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

import _p74_kit as kit  # noqa: E402
from _runner import Suite  # noqa: E402
from test_p79be import strong  # noqa: E402

from wp.app import journal_text  # noqa: E402
from wp.app import ui_data  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import items as itm  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p93_fight")


def _parry(amount):
    s, w = strong("parry%d" % amount)
    entry = dict(ui_data.catalog_entry(s, "weapons", "dagger"), durability=11, hp=5)
    s.dispatch("catalog_add", kind="weapons", entry=entry)
    s.dispatch("equip_hands", iid=s.character.items[-1].iid)
    held = s.character.items[-1]
    assert itm.in_hand(held), held
    s.dispatch("start_combat")
    kit.settle()
    balance = s.character.balance_current
    acts = w.blocks["combat"].open_rare()
    acts["parried:" + held.iid].trigger()
    dlg = w.blocks["resources"].dialog      # package 94 C5: the damage window with the weapon chosen
    assert dlg.where == held.iid
    dlg.amount.setText(str(amount))
    dlg.apply()
    now = s.character.item(held.iid)
    return 5 if now.hp_current is None else now.hp_current, s.character.balance_current == balance


# hardness 11: 12 -> one full hardness, 22 -> two, 10 -> none; the balance of the hero is not touched
S.case("parry 12", "damage 12 on hardness 11: -1 HP of the weapon", (4, True))(lambda: _parry(12))
S.case("parry 22", "damage 22 on hardness 11: -2", (3, True))(lambda: _parry(22))
S.case("parry 10", "damage 10: no notch", (5, True))(lambda: _parry(10))


def _said(ch, lang="ru"):
    return journal_text.text(ch.log[-1], lang, ch)


def _end():
    ch = dispatch(replace(Character(), trauma=2), "start_combat").state
    ch = replace(ch, trauma=5, morale_scale=-2)
    out = dispatch(ch, "end_combat").state
    again = dispatch(out, "start_combat").state
    rest = dispatch(ch, "long_rest_end_combat").state
    return _said(out), (out.fight_morale, out.fight_ot, out.morale_scale), (again.fight_morale, again.fight_ot), _said(rest)


# OT 2 at the start, 5 at the end: 3 of this fight; the scale -2 = morale -1 (RULES/defense.md: half), as the screen shows it (package 94 C2)
S.case("end", "the end of the combat says the morale and the OT of this fight and keeps both until the next one",
       ("\u0411\u043e\u0439 \u043e\u043a\u043e\u043d\u0447\u0435\u043d: \u043c\u043e\u0440\u0430\u043b\u044c \u22121, \u041e\u0422 \u0437\u0430 \u0431\u043e\u0439 3", (-1, 3, 0), (None, None), "\u0411\u043e\u0439 \u043e\u043a\u043e\u043d\u0447\u0435\u043d \u0438 \u0434\u043e\u043b\u0433\u0438\u0439 \u043e\u0442\u0434\u044b\u0445: \u043c\u043e\u0440\u0430\u043b\u044c \u22121, \u041e\u0422 \u0437\u0430 \u0431\u043e\u0439 3"))(_end)


def _old():
    ch = replace(dispatch(Character(), "start_combat").state, combat_ot_start=None, trauma=4)
    out = dispatch(ch, "end_combat").state
    return _said(out), out.fight_morale, out.fight_ot


S.case("old file", "a combat begun by an older version says nothing more", ("\u0411\u043e\u0439 \u043e\u043a\u043e\u043d\u0447\u0435\u043d", None, None))(_old)


def _warned():
    """A6.1 (the random mouse): a hit below 0 HP inside the damage window; the same warning in every place that says a result."""
    from wp.app.session import DispatchResult
    s, w = strong("warned")
    s.ask_negative_state = None
    bar = w.blocks["resources"]
    dlg = bar.open_damage()
    dlg.amount.setText(str(s.character.hp_current + 1))
    dlg.apply()
    said, out = bar.message.text(), []
    r = DispatchResult(True, info={"warnings": (("negative_state_default", 2),)})
    for b in (bar, w.blocks["combat"], w.blocks["tabs"]):
        b._result(r)
        out.append("\u2212" + "2" in b.message.text())
    return "\u2212" + "2" in said, out


S.case("a warning with values", "a warning that carries numbers stands in the message line of every block, and the hit is done",
       (True, [True, True, True]))(_warned)

if __name__ == "__main__":
    sys.exit(S.run())
