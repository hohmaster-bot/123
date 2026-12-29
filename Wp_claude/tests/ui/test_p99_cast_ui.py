"""Queue task 70, point 0 in the window: the line of an unfinished cast in "Possible now" with "Break off"; outside a fight the price of a
cast does not name the overload. Run: python Wp_claude/tests/ui/test_p99_cast_ui.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
import _ns_kit as nsk  # noqa: E402
from _runner import Suite  # noqa: E402

from wp.app import ui_data  # noqa: E402
from wp.core.damage import Pool  # noqa: E402
from wp.ui import cast_ui  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402

S = Suite("test_p99_cast_ui")
NAME = "Summon Monster I"
LINE = "\u0421\u043e\u0442\u0432\u043e\u0440\u044f\u0435\u0442: " + NAME + ", \u0435\u0449\u0451 1 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435"


def wizard(fight=True):
    s, w = nsk.window("wizard20", fight=fight)
    if not any(x.name == NAME for x in s.character.spells):
        assert s.dispatch("catalog_add", **ui_data.take_params(s, "spells", "summon_monster_i")).ok
    s.character = replace(s.character, mana=Pool(24, 24), actions_current=None)
    w.character_changed()
    return s, w, next(x.spid for x in s.character.spells if x.name == NAME)


def begin(s, w, spid):
    cast_ui.cast(w, w.blocks["combat"].run, spid)
    if s.character.casting == {} and w.card is not None and "go" in w.card.buttons:       # the card "which creature"
        if "count" in w.card.fields:
            w.card.fields["count"].setText("1")
        w.card.buttons["go"].click()
    nsk.settle(2)


@S.case("line", "the line and the button stand in the left column; the press breaks it off, one undo brings it back",
        (LINE, "\u041f\u0440\u0435\u0440\u0432\u0430\u0442\u044c: " + NAME, "", 1))
def _():
    s, w, spid = wizard()
    begin(s, w, spid)
    r = w.blocks["reminders"]
    rows = [(x[0], x[1], x[2]) for x in r.entries()][:2]
    rows[1][2]()
    nsk.settle(1)
    gone = r.casting() or ""
    s.undo()
    return rows[0][0], rows[1][1], gone, s.character.casting["left"]


@S.case("round", "the next round: 2 actions, the creature is there, the line is gone; the messages name neither key nor formula", (2, 1, None))
def _():
    s, w, spid = wizard()
    had = len(s.character.creatures)
    begin(s, w, spid)
    s.dispatch("tick")
    nsk.settle(1)
    return s.character.actions_current, len(s.character.creatures) - had, w.blocks["reminders"].casting()


@S.case("hover", "the hover of a cast names the overload in a fight only; one round = 4, split", (False, True, True))
def _():
    s, w, spid = wizard(fight=False)
    peace = "\n".join(tl.cast_lines(w.tr, ui_data.cast_offer(s, spid=spid)))
    s.dispatch("start_combat")
    fight = "\n".join(tl.cast_lines(w.tr, ui_data.cast_offer(s, spid=spid)))
    return "\u0435\u0440\u0435\u0433\u0440\u0443\u0437" in peace, "\u0435\u0440\u0435\u0433\u0440\u0443\u0437\u043a\u0430 +4" in fight, w.tr("cast.time_split", n=4, now=3) in fight


if __name__ == "__main__":
    sys.exit(S.run())
