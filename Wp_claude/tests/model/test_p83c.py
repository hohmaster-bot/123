"""Package 83 B (RULES/combat.md "Actions"): in combat a press spends its actions itself, one record with the press.
Hand counted: 3 actions; an attack -> 2; a spell (2) -> 0; one more attack -> 0 with a warning; three undos -> 3.
Run: python Wp_claude/tests/model/test_p83c.py"""
import os
import sys
import tempfile
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, ROOT)

from _runner import Suite  # noqa: E402

from wp.app import journal_text  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.commands.action_cmds import actions_current  # noqa: E402
from wp.commands.reaction_cmds import reactions_current  # noqa: E402
from wp.model import records as rec  # noqa: E402
from wp.model.character import Spell, Usage  # noqa: E402
from wp.model.maneuver_records import Maneuver, Special  # noqa: E402

S = Suite("test_p83c")
TMP = tempfile.mkdtemp(prefix="wp_p83c_")


def hero(tag, combat=True):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Actor")
    ch = s.character
    s.character = replace(ch, spells=ch.spells + (Spell("spark", "Spark", circle=0),))
    if combat:
        assert s.dispatch("start_combat").ok
    return s


def press(s):
    rid = rec.visible(s.character)[-1].rid
    return s.dispatch("use_attack", rid=rid)


def have(s):
    return actions_current(s.character)


def cast(s, **kw):
    r = s.dispatch("cast_spell", spid="spark", from_item=True, **kw)
    assert r.ok, r.reason
    return r


@S.case("sequence", "B: 3 actions; attack -> 2; a spell with 2 -> 0; attack -> 0 and a warning; 3 undos -> 3",
        ([3, 2, 0, 0], (("actions_short", 1, 0),), 3))
def _():
    s = hero("seq")
    seen = [have(s)]
    press(s)
    seen.append(have(s))
    cast(s)
    seen.append(have(s))
    r = press(s)
    seen.append(have(s))
    for _n in range(3):
        assert s.undo().ok
    return seen, tuple(r.info["warnings"]), have(s)


@S.case("journal", "B4: the journal line names the actions, and the shortage", (True, True))
def _():
    s = hero("jr")
    press(s)
    first = journal_text.text(s.character.log[-1], "ru", s.character)
    cast(s)
    press(s)
    last = journal_text.text(s.character.log[-1], "ru", s.character)
    from wp.i18n import i18n
    return (first.endswith(i18n.t("journal.tail.actions", "ru", n=1)),
            last.endswith(i18n.t("journal.tail.actions_short", "ru", need=1, had=0)))


@S.case("out", "B3: outside a fight nothing is spent: 3 stays", (3, 3, False))
def _():
    s = hero("out", combat=False)
    press(s)
    a = have(s)
    r = cast(s)
    return a, have(s), "actions" in r.info


@S.case("free", "B1: a free attack: the actions stay, the reaction is one less", (3, 1))
def _():
    s = hero("free")
    before = reactions_current(s.character)
    rid = rec.visible(s.character)[-1].rid
    r = s.dispatch("free_attack", rid=rid)
    assert r.ok, r.reason
    return have(s), before - reactions_current(s.character)


@S.case("changed", "B2: the own number of a record (0 = none), the old cost above 0, a number typed for one cast",
        (3, 1, 0))
def _():
    s = hero("changed")
    ch = s.character
    base = rec.visible(ch)[-1]
    s.character = replace(ch, attacks=(replace(base, actions=0, cost_actions=2),))
    s.dispatch("use_attack", rid=base.rid)
    zero = have(s)
    s.character = replace(s.character, attacks=(replace(base, cost_actions=2),))
    s.dispatch("use_attack", rid=base.rid)
    two = have(s)
    s.character = replace(s.character, actions_current=None,
                          spells=(replace(s.character.spells[0], actions=1),))
    cast(s, actions=3)
    return zero, two, have(s)


@S.case("cast_as", "B2: the Spells tab: cast for a typed number of actions, once", (2, 2))
def _():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from wp.ui.window import MainWindow
    app = QApplication.instance() or QApplication([])
    s = hero("ui")
    from wp.app import ui_data
    assert s.dispatch("set_class", class_id="volshebnik",
                      catalog={"volshebnik": ui_data.catalog_entry(s, "classes", "volshebnik")}).ok
    w = MainWindow(s, quiet=True, system_dark=True)
    w.show()
    w.blocks["tabs"].show_tab("spells")
    app.processEvents()
    page = w.blocks["tabs"].tab_page("spells")
    page.select([r[0] for r in page.rows].index("spark"))
    w.answer_int = 1
    page.act("cast_as")
    one = have(s)
    w.answer_int = 2
    page.select([r[0] for r in page.rows].index("spark"))
    page.act("cast_as")
    return one, 2 if have(s) == 0 else have(s)


@S.case("cooldown", "package 84: a special attack with a cooldown of 2 and NO charges waits; the second press is refused",
        (True, 2, "special_cooldown", 2))
def _():
    s = hero("cool")
    m = Maneuver("blow", "Blow", usage=Usage(cooldown_rounds=2), special=Special(roll="none"))
    s.character = replace(s.character, maneuvers=s.character.maneuvers + (m,))
    first = s.dispatch("use_maneuver", mid="blow")
    again = s.dispatch("use_maneuver", mid="blow")
    u = s.character.maneuvers[-1].usage
    return first.ok, u.cooldown_current, again.reason if not again.ok else "", u.cooldown_rounds


if __name__ == "__main__":
    sys.exit(S.run())
