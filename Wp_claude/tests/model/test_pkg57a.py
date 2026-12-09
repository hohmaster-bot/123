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
RAGE = "\u042f\u0440\u043e\u0441\u0442\u044c (\u043f\u0440\u0438\u043c\u0435\u0440)"
TIRED = "\u0423\u0442\u043e\u043c\u043b\u0451\u043d"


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
    return e["aftermath_rule"], e["aftermath_n"], "\u0424\u0418\u041a\u0421\u0418\u0420\u041e\u0412\u0410\u041d\u041d\u042b\u0415" in e["text"]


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


def _until_after_timed():
    timed = dict(STATUSES["fatigued"], duration="ticks", full_ticks=3)
    on = dispatch(ck.hero(), "apply_status", entry=timed).state
    gone = tick(on, 3)
    again = dispatch(gone, "apply_status", entry=dict(STATUSES["rage_example"], aftermath_rule="until_ended")).state
    t = st(tick(again, 6), TIRED)
    return st(gone, TIRED).active, st(gone, TIRED).duration, t.active, t.duration


S.case("until-after-timed", "a 3-round Utomlyon on the sheet ran out (ticks, off); a rage with the rule "
       "'until ended' makes it infinite again", (False, "ticks", True, "infinite"))(_until_after_timed)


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


# ------------------------------------------------------------------ Part 5 (Q400): enemy-side numbers
# Khaos bitvy (volshebnik.txt 117): "Pri provale cel' poluchaet uyazvimost', plyus dopolnitel'nuyu uyazvimost' za
# kazhdye 5 provala": failed by 0 -> 1, by 4 -> 1, by 7 -> 2, by 10 -> 3. Oblako ceranomansii (koldun.txt 301):
# "1 urona elektrichestvom za uroven' koldyna plyus bonusy ot samoj uyazvimosti": level 4 + bonuses 2 = 6; none -> 4.
def _chaos():
    from dataclasses import replace
    from wp.model import actives as ac
    ch = ck.taken(replace(dispatch(ck.hero(), "set_class", class_id="volshebnik").state, level=5),
                  "volsh_school_evocation_1")
    f = next(x for x in ch.feats if x.fid == "volsh_school_evocation_1")
    h = ac.hover(ch, f, f.actives[0])
    got = [dispatch(ch, "use_active", fid=f.fid, aid="chaos_vulns", asked=n).info["asked"][2] for n in (0, 4, 7, 10)]
    return h["ask"], got


S.case("chaos", "Khaos bitvy asks the failure margin: 0 -> 1, 4 -> 1, 7 -> 2, 10 -> 3", ("fail_margin", [1, 1, 2, 3]))(
    _chaos)


def _cloud():
    from dataclasses import replace
    from wp.model import actives as ac
    ch = ck.taken(replace(dispatch(ck.hero(), "set_class", class_id="koldun").state, level=4), "koldun_cerano_cloud")
    f = next(x for x in ch.feats if x.fid == "koldun_cerano_cloud")
    a = next(x for x in f.actives if x.aid == "cloud_bolt")
    h = ac.hover(ch, f, a)
    return (h["ask"], h["ask_number"][1], dispatch(ch, "use_active", fid=f.fid, aid="cloud_bolt", asked=2).info["asked"],
            dispatch(ch, "use_active", fid=f.fid, aid="cloud_bolt").info["asked"])


S.case("cloud", "Oblako ceranomansii, level 4: asks the vulnerability bonuses; 2 -> 4 + 2 = 6; none -> 4",
       ("vuln_bonus", 4, (4, 2, 6), (4, 0, 4)))(_cloud)


if __name__ == "__main__":
    sys.exit(S.run())
