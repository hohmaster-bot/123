"""Package 62 (owner 2026-12-14): ability damage / drain in play, numbers by hand from RULES/stats.md:
- "Uron kharakteristike: Sila" 2 on Str 16: Str 14 / 16, balance -4 (2 x 2), HP unchanged (it goes to the ability,
  never to HP); "Istoshchenie: Sila" 1: Str 15 / 15, balance -3 (3 x 1); both through edit_ability (the command of
  the sheet editor), the command info names it (hit, ability, points, current, max, balance_lost).
- drain is NOT restored by any rest: the short rest option "1 stat - 1 BP" restores DAMAGE only (refused when only
  drain is there), the long rest restores damage, the drain stays.
- "Snyat' istoshchenie" 1 (the permanent lowered): the max and the current back up, no balance back; the drain
  entries (when, points, the text typed) follow: a rise adds one, a fall drops the oldest points first.
- the ability Sources ("ability:<id>"): base, race, every bonus by name, damage, drain; the rows add up to the shown
  score; mark: damage / drain -> bad, an item +4 Int -> good (18), a race part -> neutral (Q443).
- Klementin's stats line: "Sil 11, Lov 10, Vyn 11, Int 14, Mud 10, Khar 11" (the owner's numbers).
Run: python Wp_claude/tests/model/test_pkg62a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
sys.path.insert(0, os.path.join(HERE, "..", "characters"))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from _runner import Suite  # noqa: E402

from wp.app import ability_hits as ah  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands.base import CommandError  # noqa: E402
from wp.core.effects import Effect  # noqa: E402
from wp.i18n import i18n  # noqa: E402
from wp.model import ability_sources as asrc  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model.character import Ability, Character, Item  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg62a")


def plain(text):
    """The minus sign as "-" (the console of run_all is not UTF-8)."""
    return str(text).replace(MINUS, "-")


MINUS = chr(0x2212)


def tr(key, **kw):
    return i18n.t(key, "ru", **kw)


def hero(balance=10, str_base=16, **kw):
    ab = dict(Character().abilities)
    ab["str"] = Ability(base=str_base)
    ab["con"] = Ability(base=18)               # a balance max above 10
    return Character(abilities=ab, balance_current=balance, hp_current=10, **kw)


def hit(ch, kind, n, ability="str", note=""):
    return dispatch(ch, "edit_ability", **ah.params(ch, ability, n, kind, note))


def _damage2():
    r = hit(hero(), ah.DAMAGE, 2)
    c = r.state
    return (dv.ability_current(c, "str"), c.abilities["str"].score_max, c.balance_current, c.hp_current,
            plain(ah.hit_text(tr, r.info)))


S.case("damage-2", "Str 16, damage 2 -> Str 14 / 16, balance 10 - 4 = 6, HP 10 unchanged; the message",
       (14, 16, 6, 10, u"\u0423\u0440\u043e\u043d \u0421\u0438\u043b\u0435 2: \u0421\u0438\u043b\u0430 14/16, "
        u"\u0431\u0430\u043b\u0430\u043d\u0441 -4"))(_damage2)


def _drain1():
    r = hit(hero(), ah.DRAIN, 1, note=u"\u0442\u0435\u043d\u044c")
    c = r.state
    return (dv.ability_current(c, "str"), c.abilities["str"].score_max, c.balance_current, r.info["hit"],
            [(n[1], n[2]) for n in c.abilities["str"].drain_notes])


S.case("drain-1", "Str 16, drain 1 -> Str 15 / 15, balance 10 - 3 = 7; one drain entry (1, the text)",
       (15, 15, 7, "drain", [(1, u"\u0442\u0435\u043d\u044c")]))(_drain1)


def _short_rest():
    c = hit(hit(hero(), ah.DAMAGE, 1).state, ah.DRAIN, 1).state       # Str 16: damage 1, drain 1 -> 14 / 15
    c = replace(c, bp_current=5)
    rested = dispatch(c, "short_rest", spends=(("stat", {"stat": "str"}),)).state
    again = None
    try:                               # only drain is left: the option "1 stat - 1 BP" has nothing to restore
        dispatch(rested, "short_rest", spends=(("stat", {"stat": "str"}),))
    except CommandError as e:
        again = e.reason
    return (dv.ability_current(rested, "str"), rested.abilities["str"].damage, rested.abilities["str"].permanent,
            again is not None)


S.case("short-rest", "short rest 1 stat - 1 BP: the damage 1 back (15 / 15), the drain 1 stays; a second time is "
       "refused (no damage left)", (15, 0, 1, True))(_short_rest)


def _long_rest():
    c = hit(hit(hero(), ah.DAMAGE, 2).state, ah.DRAIN, 2).state       # 16 - 2 drain - 2 damage = 12
    rested = dispatch(c, "long_rest").state
    return dv.ability_current(c, "str"), dv.ability_current(rested, "str"), rested.abilities["str"].permanent


S.case("long-rest", "long rest: the damage 2 back, the drain 2 stays: 12 -> 14 (max 14)", (12, 14, 2))(_long_rest)


def _undrain():
    c = hit(hit(hero(), ah.DRAIN, 2, note="a").state, ah.DRAIN, 1, note="b").state     # balance 10 - 6 - 3 = 1
    bal = c.balance_current
    r = hit(c, ah.UNDRAIN, 2)
    u = r.state
    return (bal, dv.ability_current(u, "str"), u.abilities["str"].score_max, u.balance_current, r.info["hit"],
            [(n[1], n[2]) for n in u.abilities["str"].drain_notes])


S.case("undrain", "drain 2 (a) + 1 (b) = 13 / 13, balance 1; remove 2: 15 / 15, balance still 1, the oldest points "
       "go first: (1, b) left", (1, 15, 15, 1, "undrain", [(1, "b")]))(_undrain)


def _restore():
    c = hit(hero(), ah.DAMAGE, 3).state
    r = hit(c, ah.RESTORE, 2)
    return dv.ability_current(r.state, "str"), r.state.balance_current, r.info["hit"]


S.case("restore", "damage 3 then restore 2: Str 15, balance 10 - 6 = 4 (no balance back)", (15, 4, "restore"))(_restore)


def _sources(c, a):
    total, rows = asrc.view(c, a)
    return total, sum(r["value"] for r in rows if r["counted"]), dv.ability_current(c, a)


def _rows_add():
    c = hit(hit(hero(), ah.DAMAGE, 1).state, ah.DRAIN, 1).state
    c = replace(c, items=(Item("crown", "Crown", slot="head", equipped=True, effects_off=(Effect("stat:str", 4, "enhancement"),)),))
    return _sources(c, "str"), asrc.table(c)["str"]["bonuses"], asrc.mark(c, "str")


S.case("rows-add-up", "Str 16 + item 4 - damage 1 - drain 1 = 18: the rows add up; bonuses column 4; mark bad",
       ((18, 18, 18), 4, "bad"))(_rows_add)


def _int_item():
    ab = dict(Character().abilities)
    ab["int"] = Ability(base=14)
    c = Character(abilities=ab, items=(Item("crown", "Venets", slot="head", equipped=True,
                                            effects_off=(Effect("stat:int", 4, "enhancement"),)),))
    t = asrc.table(c)["int"]
    return t["current"], t["bonuses"], t["mark"], ah.stats_line(tr, asrc.table(c))[3][1:]


S.case("int-item", "Int 14 + an item +4 -> Int 18, green (good)",
       (18, 4, "good", (u"\u0418\u043d\u0442 18", "good")))(_int_item)


def _damage_mark():
    c = hit(hero(str_base=11), ah.DAMAGE, 1).state
    return ah.stats_line(tr, asrc.table(c))[0][1:], plain(ah.parts_text(tr, asrc.table(c)["str"]))


S.case("damage-mark", "Str 11 damage 1 -> 'Sil 10' bad; marks 'uron -1'",
       ((u"\u0421\u0438\u043b 10", "bad"), u"\u0443\u0440\u043e\u043d -1"))(_damage_mark)


def _klementin():
    import make_clementine as mk
    ch = cio.load(mk.PATH)
    ch = ch[0] if isinstance(ch, tuple) else ch
    t = asrc.table(ch)
    line = ", ".join(x[1] for x in ah.stats_line(tr, t))
    return line, [x[2] for x in ah.stats_line(tr, t)], (t["con"]["race"], t["cha"]["race"])


S.case("klementin", "the owner's line; the race parts Con +2 / Cha -2 are the race column, neutral (Q443)",
       (u"\u0421\u0438\u043b 11, \u041b\u043e\u0432 10, \u0412\u044b\u043d 11, \u0418\u043d\u0442 14, "
        u"\u041c\u0443\u0434 10, \u0425\u0430\u0440 11", [""] * 6, (2, -2)))(_klementin)

S.case("when", "the stamp as a date: 20261214-130724-991 -> 14.12.2026 13:07; text kept", ("14.12.2026 13:07", "x"))(
    lambda: (ah.when_text("20261214-130724-991"), ah.when_text("x")))
S.case("parse", "the combo values of the two groups; a plain damage type is no ability hit",
       (("damage", "str"), ("drain", "cha"), None, 12))(
    lambda: (ah.parse("ability_damage:str"), ah.parse("ability_drain:cha"), ah.parse("fire"), len(ah.choices(tr))))
def _adds():
    """Two hits add up; a restore of more than the damage stops at 0; a drain removed across two entries."""
    c = hit(hit(hero(), ah.DAMAGE, 1).state, ah.DAMAGE, 2).state
    r = hit(c, ah.RESTORE, 5).state
    d = hit(hit(hero(20), ah.DRAIN, 1, note="a").state, ah.DRAIN, 2, note="b").state
    u = hit(d, ah.UNDRAIN, 2).state
    return (c.abilities["str"].damage, r.abilities["str"].damage, dv.ability_current(r, "str"),
            [(n[1], n[2]) for n in u.abilities["str"].drain_notes])


S.case("adds", "damage 1 + 2 -> 3; restore 5 -> 0 (Str 16); drain 1 (a) + 2 (b), remove 2 -> (1, b) left",
       (3, 0, 16, [(1, "b")]))(_adds)


def _shown_score():
    import make_clementine as mk
    ch = cio.load(mk.PATH)
    ch = ch[0] if isinstance(ch, tuple) else ch
    r = hit(ch, ah.DAMAGE, 1, ability="con")
    return r.info["current"], r.info["max"], plain(ah.hit_text(tr, r.info)).split(",")[0]


S.case("shown-score", "Klementin Con 9 + race 2 = 11, damage 1: the message says 10/11 (the score of the sheet)",
       (10, 11, u"\u0423\u0440\u043e\u043d \u0412\u044b\u043d\u043e\u0441\u043b\u0438\u0432\u043e\u0441\u0442\u0438 1: "
        u"\u0412\u044b\u043d\u043e\u0441\u043b\u0438\u0432\u043e\u0441\u0442\u044c 10/11"))(_shown_score)
S.case("editor-hit", "the sheet editor field (damage 2 typed) gives the same journal words", "damage")(
    lambda: dispatch(hero(), "edit_ability", name="str", damage=2).state.log[-1].result["hit"])

if __name__ == "__main__":
    sys.exit(S.run())
