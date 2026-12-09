"""Package 58 P9 (owner 2026-12-09, RULES/buffs.md "Long spell statuses"): a spell status lasting MORE than 20 rounds is
put on UNTIL ENDED (no countdown, no timer); 20 rounds or less keeps the timer. Numbers by hand from the owner text and
the spell formulas of the catalog:
- Entangle (10 x level) as a timer: level 2 = 20 rounds -> timer 20; level 3 = 30 -> until ended (30 kept for the hover).
- Haste (level rounds): level 20 -> timer 20; level 21 -> until ended.
- Mage Armor (600 x level): level 3 = 1800 -> until ended, AC +4 still counts, the text "1 hour/level (D)" kept.
- Bull's Strength (10 x level): level 5 = 50 -> until ended, Str 10 -> 14.
- The tick does not lower an until-ended status; save / load keeps the text and the rounds.
- An ally's spell from the spell catalog ("Primenit'", rounds typed): 21 -> until ended, 20 -> timer 20.
- A plain catalog status (not a spell) keeps the typed rounds, 30 -> timer 30 (assumption Q420).
Run: python Wp_claude/tests/model/test_pkg58a.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402
import class_kit as ck  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.commands import status_cmds as sc  # noqa: E402
from wp.commands.catalog_take_cmds import status_block  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402
from wp.model import stats_view as stv  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_pkg58a")
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
BY_NAME = {e["name"]: e for e in cs.load_shipped("spells").entries}
STATUSES = {e["id"]: e for e in cs.load_shipped("statuses").entries}


def _spell(level, name):
    return dispatch(replace(ck.hero(), level=level), "catalog_add", kind="spells", entry=BY_NAME[name]).state


def _on(level, name, timer=False):
    ch = _spell(level, name)
    r = dispatch(ch, "spell_status", spid=ch.spells[-1].spid, index=0, timer=timer)
    st = next(s for s in r.state.statuses if s.sid == r.info["sid"])
    return ch, r, st


def _shape(st):
    return st.duration, st.remaining, st.nominal_rounds, st.active


S.case("entangle-20-timer", "Entangle timer at level 2 = 20 rounds: the timer stays (ticks, 20 left)",
       (ef.TICKS, 20, 0, True))(lambda: _shape(_on(2, "Entangle", True)[2]))
S.case("entangle-30-until-ended", "Entangle timer at level 3 = 30 rounds: until ended, 30 kept for the hover",
       (ef.INFINITE, 0, 30, True))(lambda: _shape(_on(3, "Entangle", True)[2]))
S.case("haste-20", "Haste at level 20 = 20 rounds: the timer stays", (ef.TICKS, 20, 0, True))(
    lambda: _shape(_on(20, "Haste")[2]))
S.case("haste-21", "Haste at level 21 = 21 rounds: until ended", (ef.INFINITE, 0, 21, True))(
    lambda: _shape(_on(21, "Haste")[2]))


def _mage_armor():
    ch, r, st = _on(3, "Mage Armor")
    return _shape(st) + (st.duration_text, dv.ac(r.state) - dv.ac(ch), r.info["rounds"], r.info["until_ended"])


S.case("mage-armor-3", "Mage Armor level 3: 600 x 3 = 1800 > 20 -> until ended, the text kept, AC +4",
       (ef.INFINITE, 0, 1800, True, "1 hour/level (D)", 4, 1800, True))(_mage_armor)


def _bull():
    ch, r, st = _on(5, "Bull's Strength")
    return _shape(st) + (stv.ability_score(r.state, "str") if hasattr(stv, "ability_score") else
                         dv.ability_current(r.state, "str"),)


S.case("bull-5", "Bull's Strength level 5: 10 x 5 = 50 -> until ended, Str 10 -> 14", (ef.INFINITE, 0, 50, True, 14))(
    _bull)


def _ticks():
    ch, r, st = _on(3, "Mage Armor")
    after = r.state
    for _ in range(25):
        after = dispatch(after, "tick").state
    s2 = next(s for s in after.statuses if s.sid == st.sid)
    return s2.active, s2.duration, s2.remaining


S.case("tick-no-countdown", "25 ticks later Mage Armor is still on, no countdown", (True, ef.INFINITE, 0))(_ticks)


def _io():
    ch, r, st = _on(3, "Mage Armor")
    back = cio.loads(cio.dumps(r.state))
    s2 = next(s for s in back.statuses if s.sid == st.sid)
    return s2.duration_text, s2.nominal_rounds, s2.duration


S.case("save-load", "save / load keeps the original text and the rounds", ("1 hour/level (D)", 1800, ef.INFINITE))(_io)


def _again():
    """Haste at level 20 (timer), ended by hand, the caster reaches level 21, cast again: the SAME entry is until ended
    (no second copy); and back at level 20 the timer again."""
    ch, r, st = _on(20, "Haste")
    off = dispatch(r.state, "remove_status", sid=st.sid).state
    up = dispatch(replace(off, level=21), "spell_status", spid=ch.spells[-1].spid, index=0).state
    mine = [s for s in up.statuses if s.name == st.name]
    off2 = dispatch(up, "remove_status", sid=st.sid).state
    down = dispatch(replace(off2, level=20), "spell_status", spid=ch.spells[-1].spid, index=0).state
    back = [s for s in down.statuses if s.name == st.name]
    return len(mine), _shape(mine[0]), len(back), _shape(back[0])


S.case("on-again", "Haste 20 -> ended -> level 21 -> cast again: one entry, until ended; level 20 again: timer 20",
       (1, (ef.INFINITE, 0, 21, True), 1, (ef.TICKS, 20, 0, True)))(_again)


def _ally(rounds):
    e = BY_NAME["Haste"]
    row = status_block(e)[0]
    ent = dict(sc.row_entry(_Sp(e["id"], e["name"], e.get("duration", "")), row, 0), id="spellcat_haste_0")
    r = dispatch(ck.hero(), "apply_status", entry=ent, ticks=rounds, source="spell:catalog:" + e["id"])
    st = r.state.statuses[-1]
    return _shape(st) + (st.duration_text,)


class _Sp:
    def __init__(self, spid, name, duration):
        self.spid, self.name, self.duration = spid, name, duration


S.case("ally-21", "an ally's Haste from the spell catalog, 21 rounds typed: until ended, the text kept",
       (ef.INFINITE, 0, 21, True, "1 round/level"))(lambda: _ally(21))
S.case("ally-20", "an ally's Haste, 20 rounds typed: the timer 20", (ef.TICKS, 20, 0, True, "1 round/level"))(
    lambda: _ally(20))


def _plain():
    r = dispatch(ck.hero(), "apply_status", entry=STATUSES["haste"], ticks=30)
    return _shape(r.state.statuses[-1])


S.case("plain-catalog-30", "a plain catalog status (not a spell), 30 rounds typed: the timer 30 (Q420)",
       (ef.TICKS, 30, 0, True))(_plain)


def _const():
    from wp.rules_data import rules as rd
    return int(rd.const("tick.spell_until_ended_over"))


S.case("const", "the limit is the rule constant tick.spell_until_ended_over = 20", 20)(_const)

if __name__ == "__main__":
    sys.exit(S.run())
