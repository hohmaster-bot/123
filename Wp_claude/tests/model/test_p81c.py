"""Package 81 part C (owner 2026-12-23): stacks of a status, "damage taken", the base status Vulnerability and the
reactions counted by the spent ones. Numbers by hand from the package and RULES (buffs.md "Stacks", defense.md,
combat.md "Reactions").
  C1 a status hangs 1-9 times: every amount counts N times inside its own source; bonuses of one type still do not add.
  C2 "damage taken" (package 83 A4): once per hit, to the first HP row with damage, before every reduction; once for
     every status that deals damage by rounds.
  C3 Vulnerability: +2 damage taken and -1 reaction per stack; in combat 1 action takes one off.
Run: python Wp_claude/tests/model/test_p81c.py"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.app import quick_cells as qc  # noqa: E402
from wp.app import status_list as sl  # noqa: E402
from wp.app.session import Session  # noqa: E402
from wp.catalog import convert  # noqa: E402
from wp.catalog import store as cs  # noqa: E402
from wp.commands import CommandError, dispatch  # noqa: E402
from wp.commands import reaction_cmds as rc  # noqa: E402
from wp.core import dice as dc  # noqa: E402
from wp.core.damage import Reductions  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.core.effects import Effect, Status  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import effect_form  # noqa: E402
from wp.model import hit_parts as hp  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import character_io  # noqa: E402
from dataclasses import replace  # noqa: E402

S = Suite("test_p81c")
TMP = tempfile.mkdtemp(prefix="wp_p81c_")
ENTRY = next(e for e in cs.load_shipped("statuses").entries if e["id"] == "vulnerability")


def vul():
    return convert.status_from_entry(ENTRY)


def put(ch, status, stacks=0):
    """(the character with the status running, its sid)."""
    ch = dispatch(ch, "add_status", status=status, active=True).state
    sid = ch.statuses[-1].sid
    if stacks:
        ch = dispatch(ch, "set_status_stacks", sid=sid, stacks=stacks).state
    return ch, sid


def off(ch, sid):
    return dispatch(ch, "remove_status", sid=sid).state


def hero(**kw):
    return Character(name="Hero", **dict(dict(reactions=1, hp_rolls=(8,), balance_current=20), **kw))


def full(ch):
    return replace(ch, hp_current=dv.hp_max(ch))


def loss(ch, rows):
    """(HP lost, balance lost) of one hit."""
    r = dispatch(ch, "take_hit", rows=rows).state
    return ch.hp_current - r.hp_current, ch.balance_current - r.balance_current


# ---------------------------------------------------------------- C1 stacks
def buff(value=1, btype="flat", sid="", **kw):
    return Status("Buff" + sid, sid=sid, effects=(Effect("speed", value, btype),), **kw)


def speed(ch):
    from wp.model import sheet_targets as stg
    return stg.value(ch, "speed")


def _three():
    ch, sid = put(hero(), buff(1), 3)
    return speed(ch), speed(off(ch, sid))


S.case("stacks-three", "C1: a +1 status x3 gives +3; ended: nothing", (3, 0))(_three)


def _typed():
    ch, _ = put(hero(), buff(1, "morale", "a"), 3)
    ch, _ = put(ch, buff(2, "morale", "b"), 1)
    return speed(ch)


S.case("stacks-typed", "C1: two statuses of one bonus type, x3 of +1 and x1 of +2: the larger (3), they do not add", 3)(
    _typed)


def _formula():
    ch, _ = put(hero(), Status("F", effects=(Effect("speed", "1 + 1"),)), 3)
    return speed(ch)


S.case("stacks-formula", "C1: a formula counts N times too", 6)(_formula)


def _cumulative():
    ch, _ = put(hero(), Status("Hunt", effects=(Effect("speed", "stacks * 2"),)), 3)
    return speed(ch)


S.case("stacks-own-formula", "C1: a status that reads 'stacks' itself: the row sets the number, nothing counts twice", 6)(
    _cumulative)


def _flags():
    st = Status("F", effects=(Effect("cannot_be_flanked", 1), Effect("speed", "all")), stacks=3)
    a, b = ef.effects_of(st)
    return a.value, b.resolve() == ef.ALL_VALUE


S.case("stacks-flags", "C1: a flag and 'all' are no amounts: not multiplied", (1, True))(_flags)


def _rounds():
    ch, sid = put(hero(hp_rolls=(8,)), Status("Burn", per_tick_hp=-2, duration=ef.TICKS, full_ticks=2), 3)
    ch = full(ch)
    one = dispatch(ch, "tick").state
    two = dispatch(one, "tick").state
    return (ch.hp_current - one.hp_current, one.statuses[0].remaining, one.statuses[0].stacks,
            two.statuses[0].active, two.statuses[0].stacks)


S.case("stacks-rounds", "C1: damage by rounds counts N times (2 x 3); one duration for all stacks; the end forgets them",
       (6, 1, 3, False, 0))(_rounds)


class _Max:
    def randint(self, a, b):
        return b


def _dice():
    ch, _ = put(hero(), Status("Acid", per_tick_dice="1d4", duration=ef.END_OF_COMBAT), 3)
    ch = full(ch)
    with dc.using(_Max()):
        after = dispatch(ch, "tick").state
    return ch.hp_current - after.hp_current


S.case("stacks-dice", "C1: the dice of a damage by rounds are taken N times (3d4, all fours)", 12)(_dice)


def _range():
    ch, sid = put(hero(), buff())
    out = []
    for n in (0, 10, 9):
        try:
            dispatch(ch, "set_status_stacks", sid=sid, stacks=n)
            out.append("ok")
        except CommandError as e:
            out.append(e.reason)
    return tuple(out)


S.case("stacks-range", "C1: only 1 ... 9", ("status_stacks_range", "status_stacks_range", "ok"))(_range)


def _name():
    s = Session(os.path.join(TMP, "name", "characters"), os.path.join(TMP, "name", "settings"))
    s.new("Hero", hero())
    s.dispatch("add_status", status=vul(), active=True)
    sid = s.character.statuses[0].sid
    words = [sl.title(None, sl.items(s)[0])]
    s.dispatch("set_status_stacks", sid=sid, stacks=2)
    words.append(sl.title(None, sl.items(s)[0]))
    cell = {"kind": qc.STATUS, "id": qc.SID + sid, "name": ""}
    words.append(qc.state(s, lambda k, **kw: i18n.t(k, "ru", **kw), "ru", cell).name)
    s.undo()
    words.append(sl.title(None, sl.items(s)[0]))
    return words


V = "\u0423\u044f\u0437\u0432\u0438\u043c\u043e\u0441\u0442\u044c"
S.case("stacks-name-undo", "C1: from 2 the number stands beside the name (box, quick panel); undo takes it back",
       [V, V + " \u00d72", V + " \u00d72", V])(_name)


def _save():
    ch, _ = put(hero(), vul(), 4)
    back = character_io.loads(character_io.dumps(ch))
    return back.statuses[0].stacks, back.statuses[0].tags


S.case("stacks-save", "C1: the number is saved with the character", (4, ("shed_by_action",)))(_save)


# ---------------------------------------------------------------- C2 damage taken
def _two_vul():
    ch, _ = put(hero(), vul(), 2)
    return loss(full(ch), ((1,),))


S.case("hit-two", "C2: two vulnerabilities, a hit of 1, no DR, full balance: 5 HP and 5 balance", (5, 5))(_two_vul)


def _dr():
    ch, _ = put(hero(), Status("DR", effects=(Effect("dr", 3),)))
    ch, _ = put(ch, vul(), 2)
    return loss(full(ch), ((1, "slashing"),))


S.case("hit-dr", "C2: the addition goes before DR: 1 + 4 = 5, DR 3 -> 2", (2, 2))(_dr)


def _parts():
    ch, _ = put(hero(), vul())
    ch = full(ch)
    r = dispatch(ch, "take_hit", rows=((1, "fire"), (3, "slashing")))
    return ch.hp_current - r.state.hp_current, r.info["report"].after_reduction


S.case("hit-parts", "C2: a hit of two parts gets it once (1 + 3 + 2)", (6, 6))(_parts)


def _bleed():
    ch, _ = put(hero(), Status("Bleed", per_tick_hp=-2, duration=ef.END_OF_COMBAT))
    ch, _ = put(ch, vul(), 3)
    ch = full(ch)
    return ch.hp_current - dispatch(ch, "tick").state.hp_current


S.case("hit-bleed", "package 83 A4: bleeding 2 and three vulnerabilities (+6): 8", 8)(_bleed)


def _bleeds(stacks_of, plus=3):
    ch = hero(balance_current=40)
    for i, (hp, n) in enumerate(stacks_of):
        ch, _ = put(ch, Status("Bleed%d" % i, per_tick_hp=-hp, duration=ef.END_OF_COMBAT), n)
    ch, _ = put(ch, vul(), plus)
    ch = full(ch)
    return ch.hp_current - dispatch(ch, "tick").state.hp_current


S.case("bleed-stacks", "package 83 A4: bleeding 2 with 3 stacks and +6: 6 + 6 = 12", 12)(lambda: _bleeds(((2, 3),)))
S.case("bleed-two", "package 83 A4: two statuses 2 and 1 and +6: 8 + 7", 15)(lambda: _bleeds(((2, 0), (1, 0))))


def _dying():
    ch, _ = put(hero(balance_current=40), vul(), 3)
    ch = replace(ch, hp_current=-1, negative_state="dying")
    return ch.hp_current - dispatch(ch, "tick").state.hp_current


S.case("dying-nothing", "package 83 A4: the HP loss of dying is no damage: 2", 2)(_dying)


def _first_row():
    ch, _ = put(hero(), vul(), 3)
    got = hp.reduced(ch, hp.parse(((4, "slashing"), (9, "fire"))))
    return got[0].added, got[1].added, got[0].after, got[1].after


S.case("first-row", "package 83 A4: 4 slashing + 9 fire, +6: the slashing row takes it", (6, 0, 10, 9))(_first_row)


def _percent_after():
    ch, _ = put(hero(), vul(), 3)
    r = dispatch(full(ch), "take_damage", amount=5, dtype="fire", reductions=Reductions(percent={"fire": 50}))
    return r.info["report"].after_reduction


S.case("before-percent", "package 83 A4: (5 + 6) halved = 6, rounded up", 6)(_percent_after)


def _stat():
    ch, _ = put(hero(balance_current=40), vul())
    r = dispatch(full(ch), "take_hit", rows=((2, "str:damage"),))
    return r.state.abilities["str"].damage, r.info["report"].balance_loss


S.case("stat-only", "package 83 A4: 2 damage to Str with +2: 4 (balance 2 x 4)", (4, 8))(_stat)


def _balance_only():
    ch, _ = put(hero(), vul())
    ch = full(ch)
    r = dispatch(ch, "damage_to_balance", amount=3).state
    return ch.hp_current - r.hp_current, ch.balance_current - r.balance_current


S.case("hit-balance-only", "C2: damage to the balance alone is no hit", (0, 3))(_balance_only)


def _negative():
    try:
        effect_form.build({"target": "damage_taken", "value": "-2"})
        refused = ""
    except effect_form.EffectFormError as e:
        refused = e.reason
    ch, _ = put(hero(), Status("odd", effects=(Effect("damage_taken", -2),)))
    return refused, loss(full(ch), ((3,),))[0], "damage_taken" in effect_form.targets()


S.case("hit-negative", "C2: the form refuses a negative number; a stored one takes nothing off; the target is offered",
       ("damage_taken_positive", 3, True))(_negative)


# ---------------------------------------------------------------- C3 Vulnerability and the reactions
def reactions(ch):
    return rc.reactions_current(ch), rc.reactions_max(ch)


def _one():
    ch, sid = put(hero(), vul())
    return reactions(ch), reactions(off(ch, sid))


S.case("reactions-one", "C3: 1 of 1, one vulnerability -> 0 of 0; it goes -> 1 of 1", ((0, 0), (1, 1)))(_one)


def _spent_first():
    ch = dispatch(hero(), "spend_reaction").state
    ch, sid = put(ch, vul())
    return reactions(ch), reactions(off(ch, sid))


S.case("reactions-spent", "C3: spent, then vulnerability, then it goes: the spent one does not come back", ((0, 0), (0, 1)))(
    _spent_first)


def _two():
    a, sid = put(hero(reactions=2), vul())
    b = dispatch(a, "set_status_stacks", sid=sid, stacks=2).state
    c = dispatch(a, "set_status_stacks", sid=sid, stacks=5).state
    return reactions(a), reactions(b), reactions(c)


S.case("reactions-two", "C3: 2 of 2: one -> 1 of 1, two -> 0 of 0, five -> still 0 of 0", ((1, 1), (0, 0), (0, 0)))(_two)


def _spend_under():
    ch, sid = put(hero(reactions=2), vul())
    spent = dispatch(ch, "spend_reaction").state
    later = off(spent, sid)
    back = dispatch(spent, "return_reaction").state
    return reactions(spent), reactions(later), reactions(back), reactions(off(back, sid))


S.case("reactions-under", "C3: spent while it hangs: 0 of 1, then 1 of 2; given back: 1 of 1, then 2 of 2",
       ((0, 1), (1, 2), (1, 1), (2, 2)))(_spend_under)


def _old_file():
    ch = hero(reactions=2, reactions_current=1)
    return reactions(character_io.loads(character_io.dumps(ch)))


S.case("reactions-old", "compat: a file with reactions_current opens with the same numbers", (1, 2))(_old_file)


def _shed():
    ch = dispatch(hero(), "start_combat").state
    ch, sid = put(ch, vul(), 2)
    a = dispatch(ch, "shed_status", sid=sid).state
    b = dispatch(a, "shed_status", sid=sid).state
    from wp.commands import action_cmds as ac
    return (ac.actions_current(a), a.statuses[0].active, a.statuses[0].stacks, ac.actions_current(b),
            b.statuses[0].active, ac.SHED_TAG in b.statuses[0].tags)


S.case("shed", "C3: 1 action takes one off; at one the status ends", (2, True, 1, 1, False, True))(_shed)


def _shed_other():
    ch, sid = put(hero(), buff())
    try:
        dispatch(ch, "shed_status", sid=sid)
    except CommandError as e:
        return e.reason


S.case("shed-other", "C3: only a status that says so is shaken off", "status_not_shed")(_shed_other)


def _lasts():
    ch = dispatch(hero(), "start_combat").state
    ch, _ = put(ch, vul())
    for _ in range(3):
        ch = dispatch(ch, "tick").state
    on = ch.statuses[0].active
    return ENTRY["source_kind"], ENTRY["kind"], on, dispatch(ch, "end_combat").state.statuses[0].active


S.case("lasts", "C3: a basic debuff; it never drops by rounds and ends with the combat", ("basic", "debuff", True, False))(
    _lasts)

if __name__ == "__main__":
    sys.exit(S.run())
