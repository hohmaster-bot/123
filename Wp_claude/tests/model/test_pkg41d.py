"""Package 41 P4 (owner decision 1): the rule constants list editor (wp/app/rule_constants.py: set_rule_setting /
reset_rule_setting), own pools and attack records / maneuvers through the generic form (D40). Numbers by hand from
RULES/resources.md "Comfort per fight" (|morale| capped at 5, minus fight_minus, at most fight_max: 5 -> 4) and
buffs.md (a pool refills to its max by its rest rule). Hero: every stat 10, level 1.
Run: python Wp_claude/tests/model/test_pkg41d.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import forms  # noqa: E402
from wp.app import rule_constants as rc  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.model import fight_comfort as fc  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.rules_data import rules as rd  # noqa: E402

S = Suite("test_pkg41d")
TMP = tempfile.mkdtemp(prefix="wp_p41d_")


def session(tag):
    s = Session(os.path.join(TMP, tag, "characters"), os.path.join(TMP, tag, "settings"))
    s.new("Hero", Character())
    return s


def gain(ch, m=5):
    with rd.using(ch):
        return fc.gain(ch, m)


def _constant():
    s = session("const")
    found = [r[0] for r in rc.rows(s, "fight_minus")]
    before = gain(s.character)
    rc.set_value(s, "comfort.fight_minus", "2")
    changed = gain(s.character), [r[4] for r in rc.rows(s, "fight_minus")]
    rc.reset(s, "comfort.fight_minus")
    after_reset = gain(s.character)
    rc.set_value(s, "comfort.fight_minus", "3")
    s.undo()
    return found, before, changed, after_reset, gain(s.character)


# |morale| 5: min(4, 5 - 1) = 4; fight_minus 2 -> min(4, 5 - 2) = 3; reset -> 4; 3 then undo -> 4
S.case("constant", "decision 1: the constants list (search 'fight_minus'); comfort per fight at |morale| 5: 4 -> "
       "fight_minus 2 -> 3 (changed); reset -> 4; set 3 and undo -> 4",
       (["comfort.fight_minus"], 4, (3, [True]), 4, 4))(_constant)


def _bad_constant():
    s = session("badconst")
    try:
        rc.set_value(s, "comfort.fight_minus", "lots")
        return "saved"
    except forms.FormError as e:
        return e.key, s.character.rules_settings.constants


S.case("bad-constant", "decision 2: a bad constant value -> its message, nothing saved", ("form.bad_int", {}))(
    _bad_constant)


def _pool():
    s = session("pool")
    s.dispatch("add_pool", name="Ki")
    pid = s.character.pools[-1].pid
    forms.apply(s, "pools", {"max": "level + 2", "restore": "short_rest"}, pid)
    s.dispatch("spend_pool", pid=pid, n=3)
    spent = s.view("resources")["pools"][-1][2]["current"]
    s.dispatch("short_rest")
    v = s.view("resources")["pools"][-1]
    bad = None
    try:
        forms.apply(s, "pools", {"max": "level +"}, pid)
    except forms.FormError as e:
        bad = e.key
    return v[1], spent, v[2]["current"], v[2]["max"], bad


# max level + 2 = 3; spend 3 -> 0; the short rest refills to 3; a broken formula refused
S.case("pool", "decision 1: a new pool Ki (max 'level + 2' = 3, short rest) in the resources view: spend 3 -> 0, "
       "short rest -> 3; a bad formula refused", ("Ki", 0, 3, 3, "form.bad_formula"))(_pool)


def _attack():
    s = session("attack")
    s.dispatch("add_attack", iid="unarmed", group="unarmed_combat")
    rid = s.character.attacks[-1].rid
    forms.apply(s, "attacks", {"cost_actions": "1", "primary": True}, rid)
    shown = rid in repr(s.view("attacks"))
    rec = s.character.attacks[-1]
    s.dispatch("add_maneuver", name="Trip")
    mid = s.character.maneuvers[-1].mid
    forms.apply(s, "maneuvers", {"to_hit": "2", "description": "knock down"}, mid)
    m = s.character.maneuvers[-1]
    s.undo()
    return rec.cost_actions, rec.primary, shown, (m.to_hit, m.description), s.character.maneuvers[-1].to_hit


S.case("attack-maneuver", "decision 1: a new attack record (unarmed) edited (1 action, primary) shows in the attacks "
       "view; a maneuver edited (+2, text), undo -> 0", (1, True, True, (2, "knock down"), 0))(_attack)

if __name__ == "__main__":
    sys.exit(S.run())
