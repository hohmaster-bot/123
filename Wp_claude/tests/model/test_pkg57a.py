"""Package 57 (core): the aftermath duration "x rounds lasted" (owner Q404), own status sources in the catalog (Q405).
Numbers by hand (owner answer Q404: "the AFTERMATH duration = TWICE the number of rounds the source status ACTUALLY
lasted (rage lasted 6 rounds -> Utomlyon 12 rounds; rage ended by hand after 3 rounds -> 6)"):
- the rage example (6 rounds, aftermath fatigued, rule lasted x 2): 6 ticks -> the rage ran 6 rounds, fatigued
  12 rounds (Str 8); 11 more ticks: still on, 1 left; the 12th: off.
- the rage ended by hand after 3 ticks: ran 3 rounds -> fatigued 6 rounds.
- the rage ended at once (0 rounds ran): 0 x 2 = 0 rounds -> no aftermath (Q412).
- rule rounds 5 -> 5 rounds; rule until_ended -> fatigued infinite; rule "" -> its own duration (infinite).
- factor 0 with the rule lasted -> the constant tick.aftermath_lasted_factor (2): 4 rounds ran -> 8.
- asked + lasted: a reminder; the sheet entry already has 12 rounds; pressed -> 12 rounds left.
- an inactive status does not count; a status "until ended" counts too (2 ticks -> rounds_lasted 2).
Run: python Wp_claude/tests/model/test_pkg57a.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_pkg57a")
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}
RAGE = "Ярость (пример)"
TIRED = "Утомлён"


def st(ch, name):
    return next((s for s in ch.statuses if s.name == name), None)


def tick(ch, n=1):
    for _ in range(n):
        ch = dispatch(ch, "tick").state
    return ch


def rage(**kw):
    return dispatch(ck.hero(), "apply_status", entry=dict(STATUSES["rage_example"], **kw)).state


def _example():
    e = STATUSES["rage_example"]
    return e["aftermath_rule"], e["aftermath_n"], "ФИКСИРОВАННЫЕ" in e["text"]


S.case("example-data", "the rage example: rule lasted, factor 2; the text says the numbers are FIXED",
       ("lasted", 2, True))(_example)


def _full():
    six = tick(rage(), 6)
    r, t = st(six, RAGE), st(six, TIRED)
    later = tick(six, 11)
    end = tick(later, 1)
    return (r.active, r.rounds_lasted, t.active, t.duration, t.remaining, dv.ability_current(six, "str"),
            st(later, TIRED).active, st(later, TIRED).remaining, st(end, TIRED).active)


S.case("lasted-6", "rage ran 6 rounds -> fatigued 12 rounds (Str 8); 11 ticks: 1 left; the 12th: off",
       (False, 6, True, "ticks", 12, 8, True, 1, False))(_full)


def _by_hand():
    three = tick(rage(), 3)
    r = dispatch(three, "remove_status", sid=st(three, RAGE).sid)
    return st(r.state, RAGE).rounds_lasted, st(r.state, TIRED).active, st(r.state, TIRED).remaining, r.info.get("aftermath")


S.case("by-hand-3", "rage ended by hand after 3 rounds -> fatigued 6 rounds",
       (3, True, 6, ((RAGE, "auto", TIRED),)))(_by_hand)


def _at_once():
    on = rage()
    r = dispatch(on, "remove_status", sid=st(on, RAGE).sid)
    t = st(r.state, TIRED)
    return t is not None and t.active, r.info.get("aftermath")


S.case("zero", "rage ended before any tick: 0 x 2 = 0 rounds, no aftermath (Q412)",
       (False, ((RAGE, "zero", "fatigued"),)))(_at_once)


def _rules():
    rounds = st(tick(rage(aftermath_rule="rounds", aftermath_n=5), 6), TIRED)
    until = st(tick(rage(aftermath_rule="until_ended"), 6), TIRED)
    own = st(tick(rage(aftermath_rule="", aftermath_n=0), 6), TIRED)
    four = tick(rage(aftermath_rule="lasted", aftermath_n=0), 4)
    const = st(dispatch(four, "remove_status", sid=st(four, RAGE).sid).state, TIRED)
    return ((rounds.duration, rounds.remaining), (until.active, until.duration), (own.active, own.duration),
            const.remaining)


S.case("rules", "rounds 5 -> 5; until ended -> infinite; '' -> own (infinite); factor 0 -> constant 2: 4 ran -> 8",
       (("ticks", 5), (True, "infinite"), (True, "infinite"), 8))(_rules)


def _ask():
    done = tick(rage(aftermath_ask=True), 6)
    t = st(done, TIRED)
    note = done.trigger_notes[-1]
    pressed = st(dispatch(done, "run_trigger_action", nid=note.nid).state, TIRED)
    return t.active, t.full_ticks, note.action, pressed.active, pressed.remaining


S.case("ask-lasted", "asked + lasted: a reminder, the entry already 12 rounds; pressed: 12 left",
       (False, 12, "add_status", True, 12))(_ask)


def _counting():
    on = dispatch(ck.hero(), "apply_status", entry=STATUSES["fatigued"]).state
    two = tick(on, 2)
    f = st(two, TIRED)
    off = dispatch(two, "remove_status", sid=f.sid).state
    idle = tick(off, 3)
    again = dispatch(idle, "activate_status", sid=f.sid).state
    return f.rounds_lasted, st(idle, TIRED).rounds_lasted, st(again, TIRED).rounds_lasted


S.case("counting", "until ended counts too (2); an inactive status does not count (still 2); switched on again: 0",
       (2, 2, 0))(_counting)


if __name__ == "__main__":
    sys.exit(S.run())
