"""Package 95R C4, C5: the miss chance on the hero (a button, never in a number of the sheet) and True Strike (for ONE roll to hit). By hand:
+5 for each full 5 caster levels, at least +5: level 1 -> 5, 4 -> 5, 9 -> 5, 10 -> 10, 19 -> 15, 20 -> 20 [OWNER 2026-12-28 11:51].
Run: python Wp_claude/tests/ui/test_p95r_rules.py"""
import os
import re
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "core"), os.path.join(HERE, "..", "model")):
    sys.path.insert(0, p)
from _runner import Suite  # noqa: E402

from wp.app import attack_rows as ar  # noqa: E402
from wp.app import miss_chance as mc  # noqa: E402
from wp.app import roll_read as rr  # noqa: E402
from wp.app import status_list as sl  # noqa: E402
from wp.app import strikes as st  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import spell_blocks as sb  # noqa: E402
from wp.ui import miss_throw  # noqa: E402
from wp.ui import roll_copy as rc  # noqa: E402

from test_p95r_read import came, ready, rid_of, spell  # noqa: E402

S = Suite("test_p95r_rules")


def gone(s, *names):
    """No status of the case before; level 1, nobody's hands changed."""
    s.character = replace(s.character, statuses=(), level=1, spells=(), actions_current=9, iterative_count=0)


def cast(s, w, eid, level=1):
    sp = spell(s, w, eid)
    s.character = replace(s.character, level=level)
    r = s.dispatch("spell_status", spid=sp, index=0)
    assert r.ok, r
    return r.info["sid"]


def hits(text):
    return re.findall(r"\[\[1d20.*? \]\]", text)


@S.case("number", "True Strike by the caster level of the cast: 1, 4, 5, 9, 10, 19, 20; insight; for one attack", ([5, 5, 5, 5, 10, 15, 20], "insight", 1, True, ef.INFINITE))
def _():
    s, w, saw, _axe = ready()
    out = []
    for level in (1, 4, 5, 9, 10, 19, 20):
        gone(s)
        sid = cast(s, w, "true_strike", level)
        x = next(x for x in s.character.statuses if x.sid == sid)
        out.append(x.effects[0].value)
    return out, x.effects[0].btype, x.attacks, x.one_roll, x.duration


@S.case("next roll", "the list says '1 roll'; the next attack has +5, the one after it not; one undo of the attack brings it back", (True, 8, True, 3, False, True))
def _():
    s, w, saw, _axe = ready()
    gone(s)
    sid = cast(s, w, "true_strike")
    said = [sl.info(w.tr, i) for i in sl.items(s) if i.key == sid]
    row = lambda: next(r["to_hit"] for r in ar.rows(s) if r["kind"] == "attack" and r["weapon"] == saw.iid)      # noqa: E731
    first = row()
    rc.copy_attack(w, rc._run(w), rid_of(s, saw))
    had = "+5[" in w.clipboard.text
    s.character = replace(s.character, iterative_count=0)
    second = row()
    on = next(x.active for x in s.character.statuses if x.sid == sid)
    s.undo()
    return (said == ["1 \u0431\u0440\u043e\u0441\u043e\u043a"]) or said, first, had, second, on, next(x.active for x in s.character.statuses if x.sid == sid)


@S.case("two weapons", "both weapons in one press: +5 only in the first roll", (2, True, False))
def _():
    s, w, saw, axe = ready()
    gone(s)
    for it, hand in ((saw, "right"), (axe, "left")):
        s.dispatch("equip_hands", iid=it.iid)
    ch = s.character
    s.character = replace(ch, items=tuple(replace(i, hand={saw.iid: "right", axe.iid: "left"}.get(i.iid, i.hand)) for i in ch.items))
    cast(s, w, "true_strike")
    rc.copy_attack(w, rc._run(w), rid_of(s, saw), "double")
    found = hits(w.clipboard.text)
    return len(found), "+5[" in found[0], "+5[" in found[-1]


@S.case("strikes", "a technique of three strikes: +5 only in the first", [True, False, False])
def _():
    s, w, saw, _axe = ready()
    gone(s)
    if not any(m.name == "Thrice" for m in s.character.maneuvers):
        assert s.dispatch("add_maneuver", name="Thrice", required_tags=(), special={"strikes": 3}).ok
    cast(s, w, "true_strike")
    mid = next(m.mid for m in s.character.maneuvers if m.name == "Thrice")
    rc.copy_maneuver(w, mid, run=rc._run(w), record=rid_of(s, saw))
    return ["+5[" in x for x in hits(w.clipboard.text)]


@S.case("rays", "two rays of one spell: +10 only in the first; the cast that rolls to hit takes it away", ([True, False], False))
def _():
    s, w, _saw, _axe = ready()
    gone(s)
    sid = cast(s, w, "true_strike", 10)
    ray = spell(s, w, "scorching_ray")
    s.character = replace(s.character, caster="mana")
    from wp.ui import run_action
    w.clipboard.text = ""
    _o, r = run_action.cast(w, s, w.tr, rc._run(w), spid=ray)
    assert r is not None and r.ok, r
    return ["+10[" in x for x in hits(w.clipboard.text)], next(x.active for x in s.character.statuses if x.sid == sid)


@S.case("maneuver", "a common maneuver is no attack roll: it gets nothing and takes nothing; a free attack is one", (False, True, True, False))
def _():
    s, w, saw, _axe = ready()
    gone(s)
    sid = cast(s, w, "true_strike")
    on = lambda: next(x.active for x in s.character.statuses if x.sid == sid)      # noqa: E731
    rc.copy_standard(w, "trip")
    trip, after = "+5[" in w.clipboard.text, on()
    rc.free_attack(w, rc._run(w), rid_of(s, saw))
    return trip, after, "+5[" in w.clipboard.text, on()


@S.case("miss chance", "Blur 20, then Displacement 50: the largest; the AC is not changed; both off: no button", (None, (20, True), (50, True), True, None))
def _():
    s, w, _saw, _axe = ready()
    gone(s)
    ac = lambda: s.view("ac") if False else s.view("sheet")["ac"] if "ac" in s.view("sheet") else None      # noqa: E731
    none, before = mc.best(s), ac()
    a = cast(s, w, "blur")
    one = mc.best(s)
    b = cast(s, w, "displacement")
    two, same = mc.best(s), ac() == before
    for sid in (a, b):
        s.dispatch("remove_status", sid=sid)
    return none, (one[0], bool(one[1])), (two[0], bool(two[1])), same, mc.best(s)


@S.case("button", "'Now possible' has the button, also without the reading; the throw 1d100 with its words; read 20 = missed, 21 = hit",
        (True, "**Strong** \u041f\u0440\u043e\u043c\u0430\u0445 20 % [[1d100 ]], 1-20 \u043c\u0438\u043c\u043e, 21-100 \u043f\u043e\u043f\u0430\u043b", True, True))
def _():
    s, w, _saw, _axe = ready(read=False)
    gone(s)
    cast(s, w, "blur")
    w.character_changed()
    from wp.ui import ns_reminders
    block = type("B", (), {"_tr": w.tr, "session": s, "win": w})()
    found = ns_reminders.NewReminders._miss_chance(block)
    found[0][2]()
    text = w.clipboard.text
    w.set_setting("roll_read", True)
    w.roll20.worker.jobs.clear()
    out = []
    for n in (20, 21):
        miss_throw.throw(w)
        came(w, (n, (n,)))
        out.append(w.messages[-1])
    return found[0][1] == "\u041f\u0440\u043e\u043c\u0430\u0445 20 %", text, "\u041c\u0438\u043c\u043e" in out[0], "\u041f\u043e\u043f\u0430\u043b" in out[1]


@S.case("old hero", "a Blur learned before this package (its own block of words, no numbers) gives the chance; a block the player wrote himself stays his", ("blur", "", "true_strike"))
def _():
    sp = type("Sp", (), {})
    a, b, c = sp(), sp(), sp()
    c.name, c.status_block = "Blur", ()
    shipped = sb.of(c)[0]
    a.name, a.status_block = "Blur", (replace(shipped, status=""),)
    b.name, b.status_block = "Blur", (replace(shipped, status="", text="My own words"),)
    c.name, c.status_block = "True Strike", ()
    return sb.of(a)[0].status, sb.of(b)[0].status, sb.of(c)[0].status


if __name__ == "__main__":
    sys.exit(S.run())
