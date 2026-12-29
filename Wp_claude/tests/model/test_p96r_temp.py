"""Queue task 40, points 2 and 7 (owner 28 Dec 2026): temporary HP of different sources do not add up, the largest counts, stacking ones are
added; the same for DR; a die inside an effect is asked, never a silent 0. Numbers by hand from RULES/resources.md "HP and temp HP".
Run: python Wp_claude/tests/model/test_p96r_temp.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog.convert import status_from_entry  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.core import dice as dc  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import defense_view as dfv  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import effect_form as fm  # noqa: E402
from wp.model import sources as src  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p96r_temp")
total = dv.temp_hp_total


def hero(**more):
    return replace(Character(), level=5, hp_current=8, **more)


def once(n, stacks=False, sid="", **more):
    return ef.Status(sid or "s%d" % n, sid=sid or "s%d" % n, one_shot=(ef.OneShot("temp_hp", n),), temp_hp_stacks=stacks, active=False, **more)


def on(ch, *statuses):
    for st in statuses:
        ch = dispatch(ch, "add_status", status=st, active=True).state
    return ch


def go(ch, command, **params):
    return dispatch(ch, command, **params).state


def effect(*effects, **more):
    return ef.Status("e", sid=more.pop("sid", "e"), effects=effects, active=False, **more)


@S.case("largest", "5 and 8 -> 8 in both orders; typed 5 and a status 8 -> 8", (8, 8, 8, 8))
def _():
    return (total(on(hero(), once(5), once(8))), total(on(hero(), once(8), once(5))), total(on(hero(temp_hp=5), once(8))),
            total(go(on(hero(), once(8)), "set_temp_hp", value=5)))


@S.case("stacking", "8 and a stacking 3 -> 11; 5 damage: 3 of the 8 and the 3 are left -> 6; 5 more -> 1 of the stacking", (11, 6, 1))
def _():
    ch = on(hero(), once(8), once(3, True))
    a = go(ch, "take_damage", amount=5)
    return total(ch), total(a), total(go(a, "take_damage", amount=5))


@S.case("overlap", "8 and 5, 4 damage: 4 left (4 and 1), no HP lost; the 8 ends: 1; the 5 ends instead: 4", (4, 8, 1, 4))
def _():
    ch = go(on(hero(), once(8), once(5)), "take_damage", amount=4)
    return total(ch), ch.hp_current, total(go(ch, "remove_status", sid="s8")), total(go(ch, "remove_status", sid="s5"))


@S.case("effects", "two abilities (manual rows) 5 and 8 -> 8 and the sources add up to it; a stacking effect of 3 -> 11", (8, 8, 11))
def _():
    ch = go(go(hero(), "source_add", number="temp_hp", name="a", value=5), "source_add", number="temp_hp", name="b", value=8)
    more = on(ch, effect(ef.Effect("temp_hp", 3, stacks=True)))
    return total(ch), sum(r["value"] for r in src.view(ch, "temp_hp")["rows"] if r["counted"]), total(more)


@S.case("whole again", "a status whose effect gives 10: all spent, ended, started again: 10, not 0; the row of 4 it lay over stays spent",
        (10, 0, 0, 10))
def _():
    ch = on(go(hero(), "source_add", number="temp_hp", name="a", value=4), effect(ef.Effect("temp_hp", "2 * level")))
    hit = go(ch, "take_damage", amount=10)
    off = go(hit, "remove_status", sid="e")
    return total(ch), total(hit), total(off), total(go(off, "activate_status", sid="e"))


@S.case("tick", "a status for one round with 6, typed 4: the round ends: 4 stay", (6, 4))
def _():
    ch = on(replace(hero(temp_hp=4), in_combat=True), once(6, duration=ef.TICKS, full_ticks=1))
    return total(ch), total(go(ch, "tick"))


AID = {"id": "aid", "name": "Aid", "effects": [{"target": "temp_hp", "value": {"dice": "1d8", "plus": "level", "max_plus": 10}}]}


@S.case("dice", "Aid of the data at level 5: the die waits as a note (1d8, fixed part 5); 6 thrown -> 11, held by the status; it ends -> 0",
        (0, ("1d8", 5), 11, 11, 0))
def _():
    ch = on(hero(), status_from_entry(AID, "aid"))
    note = ch.trigger_notes[-1]
    got = go(ch, "run_trigger_action", nid=note.nid, typed=6)
    return total(ch), (note.params["dice"], note.amount), total(got), got.statuses[-1].temp_hp_left, total(go(got, "remove_status", sid="aid"))


@S.case("dice cap", "level 14: the fixed part is at most 10", 10)
def _():
    return on(replace(hero(), level=14), status_from_entry(AID, "aid")).trigger_notes[-1].amount


@S.case("dice largest", "typed 9, Aid throws 1 + 5 = 6: 9; Aid ends: 9", (9, 9))
def _():
    ch = on(hero(temp_hp=9), status_from_entry(AID, "aid"))
    ch = go(ch, "run_trigger_action", nid=ch.trigger_notes[-1].nid, typed=1)
    return total(ch), total(go(ch, "remove_status", sid="aid"))


@S.case("creature", "the dice of a status on a creature: 11 typed for it, held by the status, it ends -> 0", (11, 0))
def _():
    ch = go(hero(), "create_creature", fields={"name": "Hawk", "tier": "simple", "hp_max": "4"})
    cid = ch.creatures[0].cid
    ch = go(ch, "creature_add_status", cid=cid, status=status_from_entry(AID, "aid"))
    ch = go(ch, "creature_temp_hp", cid=cid, value=11, sid="aid")
    from wp.core import temp_hp as thp
    shown = lambda c: thp.shown(c.creatures[0].temp_hp, c.creatures[0].statuses)      # noqa: E731
    return shown(ch), shown(go(ch, "creature_end_status", cid=cid, sid="aid"))


@S.case("creature spent", "a plain effect 2 x level = 10 on a creature of 20 HP: 6 damage: 4 left, HP 20; 6 more: 0, HP 18; the short rest leaves 0 "
        "of an Aid of 11", (10, (4, 20), (0, 18), 0))
def _():
    from wp.model import creature_live as cl
    ch = go(hero(), "create_creature", fields={"name": "Bear", "tier": "simple", "hp_max": "20"})
    at = lambda c: (cl.temp_hp(c, c.creatures[0]), c.creatures[0].hp_current)      # noqa: E731
    one = go(ch, "creature_add_status", cid="cr1", status=effect(ef.Effect("temp_hp", "2*level")))
    a = go(one, "creature_damage", cid="cr1", amount=6)
    aid = go(go(ch, "creature_add_status", cid="cr1", status=status_from_entry(AID, "aid")), "creature_temp_hp", cid="cr1", value=11, sid="aid")
    return at(one)[0], at(a), at(go(a, "creature_damage", cid="cr1", amount=6)), at(go(aid, "short_rest"))[0]


@S.case("late", "the note answered after the status ended gives nothing", 0)
def _():
    ch = on(hero(), status_from_entry(AID, "aid"))
    nid = ch.trigger_notes[-1].nid
    return total(go(go(ch, "remove_status", sid="aid"), "run_trigger_action", nid=nid, typed=5))


@S.case("dice thing", "a die of temporary HP in an ability or a thing is refused with a reason, never 0 without a word", "temp_dice_status_only")
def _():
    from wp.commands import CommandError
    from wp.model.character import Item
    ch = replace(hero(), items=(Item("ring", "Ring"),))
    try:
        go(ch, "effect_add", collection="items", oid="ring", form={"target": "temp_hp", "value": "1d10+level"})
    except CommandError as e:
        return e.reason


@S.case("split", "the die is cut out of a sum; inside brackets or multiplied it is not cut (and is refused, never 0 without a word)",
        [("1d10", "level"), ("1d8", "min(10,level)"), ("1d6", 2), ("", "2*1d6"), ("", "min(1d6,level)")])
def _():
    return [dc.split(t) for t in ("1d10 + level", "min(10,level)+1d8", "1d6+2", "2*1d6", "min(1d6,level)")]


@S.case("form", "the window of an effect: 1d10+level for temporary HP is kept as dice + formula and is shown so again", ("1d10", "level", "1d10 + level"))
def _():
    e = fm.build({"target": "temp_hp", "value": "1d10+level"})
    return e.dice, e.value, fm.form_of(e)["value"]


@S.case("dr", "DR 3 and 5 -> 5; a stacking 2 -> 7; a DR that grows with the stacks of its status: 3 stacks x 2 = 6", (5, 7, 6))
def _():
    two = on(hero(), effect(ef.Effect("dr", 3), sid="a"), effect(ef.Effect("dr", 5), sid="b"))
    grows = on(hero(), effect(ef.Effect("dr", "min(10,2*stacks)")))
    return dfv.dr(two), dfv.dr(on(two, effect(ef.Effect("dr", 2, stacks=True), sid="c"))), dfv.dr(go(grows, "set_status_stacks", sid="e", stacks=3))


if __name__ == "__main__":
    sys.exit(S.run())
