"""Package 87B B-0 in the window: a weapon called as its kind says the name once; the short name of a cell stands off its key
and its number; the recharge of an ability without one is empty; the number of actions and the tag "attack" of an ability and
of a spell are changed in their forms; the rule of the meditation stands in the window of the rest.
Run: python Wp_claude/tests/ui/test_p87b_small.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

import _p87_kit as k  # noqa: E402
from _p87_kit import fighter, kit  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import quick_cells as qc  # noqa: E402
from wp.app import quick_more as qm  # noqa: E402
from wp.app import throw_rows as tw  # noqa: E402
from wp.catalog import store  # noqa: E402
from wp.model.character import Feat, Spell  # noqa: E402
from wp.model.class_types import ClassActive  # noqa: E402
from wp.model.maneuver_records import Usage  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402
from wp.ui import tab_logic as tl  # noqa: E402
from wp.ui.form_dialog import open_form  # noqa: E402
from wp.ui.quick_panel import QuickPanel  # noqa: E402

S = Suite("test_p87b_small")
RAY = ClassActive("go", "Ray", actions=2, throw={"hit": "ranged_touch", "count": "1", "die": 6, "type": "fire"})


@S.case("once", "a thing with the name of its style: the name once; another name: the style in brackets", (True, True))
def _():
    s, w, _a, _b = fighter("once")
    gid = store.load_shipped("weapon_groups").entries[0]["id"]
    name = [r for r in ar.rows(s) if r["kind"] == "attack"][0]
    same = dict(name, way="")
    from wp.app import mastery_data as md
    title = md.group_name(s, gid)
    one = md.way_name(s, {"name": title.upper(), "way": gid})
    two = md.way_name(s, {"name": "Saw", "way": gid})
    return one == "" and qm.attack_name(w.tr, same) == name["name"], two == title


@S.case("cell", "four letters stand between the key above and the number below", (True, True, True))
def _():
    s, w, _a, _b = fighter("cell")
    c = w.findChildren(QuickPanel)[0].cells[0]
    c.state = qc.State("Name", "12")
    r = c.name_rect()
    line = c.fontMetrics().height()
    both = r.top() >= 10 and c.height() - 1 - r.bottom() >= 10
    c.state = qc.State("Name")
    return both, c.name_rect().bottom() == c.rect().bottom(), line > 0


@S.case("focus", "the ring of the focus takes no letter: a small button leaves its text as much room with it as without (seen with "
        "the real mouse: the last letter of the button was cut)", [])
def _():
    from PySide6.QtWidgets import QPushButton, QStyle, QStyleOptionButton
    s, w, _a, _b = fighter("focus")
    bad = []
    for name in ("small", ""):
        for kind in (None, "danger", "primary"):
            b = QPushButton("Change", w)
            b.setObjectName(name)
            b.setProperty("kind", kind)
            b.resize(120, 28)
            b.show()
            rooms = []
            for on in (False, True):
                o = QStyleOptionButton()
                b.initStyleOption(o)
                o.state = o.state | QStyle.State_HasFocus if on else o.state & ~QStyle.State_HasFocus
                rooms.append(b.style().subElementRect(QStyle.SE_PushButtonContents, o, b).width())
            if rooms[1] < rooms[0]:
                bad.append((name, kind, rooms))
    return bad


@S.case("message", "what was copied has no sign of a warning; another hero does not see the words of the one before",
        ("", True, True, False))
def _():
    s, w, _a, _b = fighter("message")
    rc.put(w, "/r 1d20", "Saw 1d20")
    line = w.blocks["combat"].message
    first = line.property("state") or "", bool(line.text()), not line.isHidden()
    s.new_player("Another")
    w.character_changed()
    kit.settle()
    return first + (not line.isHidden() or bool(line.text()),)


@S.case("recharge", "no recharge: an empty cell; five rounds, two left: 2 / 5", ["", "2 / 5"])
def _():
    s, w, _a, _b = fighter("recharge")
    s.character = replace(s.character, feats=(Feat("a", "A"), Feat("b", "B", usage=Usage(cooldown_rounds=5, cooldown_current=2))))
    return [r[3] for r in tl.feat_rows(s.view("sheet"))]


@S.case("ability-form", "the form of an ability: its button takes 1 action instead of 2 and is no attack of the row; one undo",
        ((2, None, -5), (1, False, 0), (2, None)))
def _():
    s, w, _a, _b = fighter("form")
    s.character = replace(s.character, feats=s.character.feats + (Feat("ray", "Ray", actives=(RAY,)),), iterative_count=1)
    w.character_changed()

    def now():
        f = next(x for x in s.character.feats if x.fid == "ray")
        return f.actives[0].actions, f.actives[0].counts_attack, tw.of_active(w.tr, s.character, f, f.actives[0])["iterative"]
    first = now()
    d = open_form(w, "feats_own", "ray")
    table = d.widgets["actives"]
    table.set_cell(0, "actions", "1")
    table.set_cell(0, "counts_attack", "false")
    assert table.add_button.isHidden()
    d.save()
    kit.settle()
    second = now()
    s.undo()
    return first, second, now()[:2]


@S.case("no-buttons", "an ability without a button has no such field", False)
def _():
    s, w, _a, _b = fighter("nobutton")
    d = open_form(w, "feats_own", "bal")
    return "actives" in d.widgets


@S.case("spell-form", "the same tick in the form of a spell", (-5, 0))
def _():
    s, w, _a, _b = fighter("spell")
    s.character = replace(s.character, spells=(Spell("ray", "Ray", 1, hit="ranged_touch"),), iterative_count=1)
    w.character_changed()
    one = tw.of_spell(w.tr, s.character, s.character.spells[0])["iterative"]
    d = open_form(w, "spells_own", "ray")
    d.set_text("counts_attack", "false")
    d.save()
    kit.settle()
    return one, tw.of_spell(w.tr, s.character, s.character.spells[0])["iterative"]


@S.case("rest", "the window of the short rest says the rule of the player's ability", True)
def _():
    from PySide6.QtWidgets import QLabel
    from wp.ui.rest_dialog import ShortRestDialog
    s, w, _a, _b = fighter("rest")
    s.character = replace(s.character, feats=s.character.feats + (Feat("med", "Rest", rest_note="four hours"),))
    d = ShortRestDialog(w, w.tr, s.view("rest"), {})
    return any("Rest: four hours" in x.text() for x in d.findChildren(QLabel, "rest_note"))


if __name__ == "__main__":
    assert k
    sys.exit(S.run())
