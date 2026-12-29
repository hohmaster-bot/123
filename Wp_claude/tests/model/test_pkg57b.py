"""Package 57 Part 3: the spell status blocks made by Wp_claude/tools/build_spell_statuses.py (circles 0-3) and the
hand-made ones. Numbers by hand from the OGL texts (owner examples):
- Mage Armor (hand-made): "+4 armor bonus to AC", 1 hour/level -> level 3: 600 x 3 = 1800 rounds, AC +4.
- Shield (hand-made): "+4 shield bonus to AC", 1 min./level -> level 3: 30 rounds, AC +4; with Mage Armor: +8
  (armor and shield are different bonus types); magic missile immunity = text.
- Color Spray (hand-made): debuff by hit dice, text only (no catalog status), escape "Volya, KS zaklinaniya", no rounds
  formula (the player rolls 2d4 / 1d4).
- Bull's Strength (made by the tool): "+4 enhancement bonus to Strength", 1 min./level -> level 5: 50 rounds,
  Str 10 -> 14.
- Fireball (instantaneous damage) and a circle 4 spell (Stoneskin) have no block.
- The tool is idempotent (a second run changes nothing), never touches a hand-made block, marks every generated row
  "[avto, proverit']" with made "auto", gives every generated status a Russian name.
Run: python Wp_claude/tests/model/test_pkg57b.py"""
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402
import class_kit as ck  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "Wp_claude", "tools"))
import build_spell_statuses as bss  # noqa: E402

from wp.catalog import store as cs  # noqa: E402
from wp.commands import dispatch  # noqa: E402
from wp.model import derived_view as dv  # noqa: E402

S = Suite("test_pkg57b")
SPELLS = {e["id"]: e for e in cs.load_shipped("spells").entries}
BY_NAME = {e["name"]: e for e in cs.load_shipped("spells").entries}
WORDS = bss.load(bss.WORDS)
FILE = bss.load(bss.SPELLS)
VOLYA = "\u0412\u043e\u043b\u044f, \u041a\u0421 \u0437\u0430\u043a\u043b\u0438\u043d\u0430\u043d\u0438\u044f"


def _spell(level, name):
    ch = replace(ck.hero(), level=level)
    return dispatch(ch, "catalog_add", kind="spells", entry=BY_NAME[name]).state


def _self(ch):
    sp = ch.spells[-1]
    return dispatch(ch, "spell_status", spid=sp.spid, index=0)


def _mage_armor():
    ch = _spell(3, "Mage Armor")
    r = _self(ch)
    both = _self(dispatch(r.state, "catalog_add", kind="spells", entry=BY_NAME["Shield"]).state)
    row = BY_NAME["Mage Armor"]["status_block"][0]
    return row["made"], r.info["rounds"], dv.ac(r.state) - dv.ac(ch), both.info["rounds"], dv.ac(both.state) - dv.ac(ch)


S.case("mage-armor-shield", "Mage Armor hand-made: level 3 -> 1800 rounds, AC +4; + Shield: 30 rounds, AC +8",
       ("hand", 1800, 4, 30, 8))(_mage_armor)


def _shield_text():
    row = BY_NAME["Shield"]["status_block"][0]
    st = next(e for e in cs.load_shipped("statuses").entries if e["id"] == row["status"])
    return row["made"], row["kind"], row["rounds"], [(x["target"], x["value"], x["btype"]) for x in st["effects"]], \
        "Magic Missile" in st["text"]


S.case("shield", "Shield: hand-made buff, 10 * level, AC +4 shield; magic missile immunity as text",
       ("hand", "buff", "10 * level", [("ac", 4, "shield")], True))(_shield_text)


def _color_spray():
    row = BY_NAME["Color Spray"]["status_block"][0]
    ch = _spell(1, "Color Spray")
    sp = ch.spells[-1]
    t = dispatch(ch, "spell_status", spid=sp.spid, index=0, timer=True).state
    on = next(s for s in t.statuses if s.source == "spell:" + sp.spid)
    return row["made"], row["kind"], row.get("status", ""), row["rounds"], row["escape_dc"] == VOLYA, on.kind, on.effects, on.duration


S.case("color-spray", "Color Spray: hand-made debuff, text only, Will escape, no formula; a timer until ended",
       ("hand", "debuff", "", "", True, "timer", (), "infinite"))(_color_spray)


def _bulls():
    ch = _spell(5, "Bull's Strength")
    r = _self(ch)
    row = BY_NAME["Bull's Strength"]["status_block"][0]
    return (row["made"], not row["text"].startswith("["), row["name"], r.info["rounds"],
            dv.ability_current(ch, "str"), dv.ability_current(r.state, "str"))


S.case("bulls-strength", "tool: Bull's Strength auto, marked, Russian name; level 5 -> 50 rounds, Str 10 -> 14 (package 91: the mark is no part of the text)",
       ("auto", True, "\u0421\u0438\u043b\u0430 \u0431\u044b\u043a\u0430", 50, 10, 14))(_bulls)


def _none():
    return BY_NAME["Fireball"].get("status_block"), BY_NAME["Stoneskin"]["circle"], BY_NAME["Stoneskin"].get("status_block")


S.case("no-status", "Fireball (instantaneous damage) and the circle 4 Stoneskin have no block", (None, 4, None))(_none)


def _counts():
    entries, statuses, lines, counts = bss.build(FILE["entries"], WORDS, bss.conditions())
    auto = [e for e in FILE["entries"] if e.get("status_block") and e["status_block"][0].get("made") == "auto"]
    kinds = {k: sum(1 for e in auto if e["status_block"][0]["kind"] == k) for k in ("buff", "debuff")}
    review = open(bss.REVIEW, encoding="utf-8").read()
    shipped = bss.load(bss.STATUSES)["entries"]
    return (kinds == {"buff": counts["buff"], "debuff": counts["debuff"]}, counts["kept"],
            len(shipped) == counts["effects"], ("buff %(buff)d, debuff %(debuff)d" % counts) in review,
            all(e["circle"] <= 3 for e in auto), all(r["text"] and r["text"][0] != "[" for e in auto
                                                      for r in e["status_block"]),
            all(any(ord(c) > 127 for c in e["status_block"][0]["name"]) for e in auto))


S.case("counts", "file counts by kind = the tool counts = the review list; 313 hand-made kept (3 pkg 56 + 3 pkg 57 + 5 pkg 95R + 302 of the audit "
       "tables, queue task 40: 309 of the classic file - True Strike, made before - 6 of circles above 3); "
       "circles 0-3 only; every auto row marked and named in Russian", (True, 313, True, True, True, True, True))(_counts)


def _idempotent():
    entries, statuses, _l, _c = bss.build(FILE["entries"], WORDS, bss.conditions())
    return entries == FILE["entries"], statuses == bss.load(bss.STATUSES)["entries"]


S.case("idempotent", "a second run of the tool gives the same spell file and the same status file", (True, True))(_idempotent)


def _hand_kept():
    es = [dict(e) for e in FILE["entries"]]
    i = next(k for k, e in enumerate(es) if e["name"] == "Bull's Strength")
    es[i]["status_block"] = [dict(es[i]["status_block"][0], made="hand", rounds="7")]
    out, _s, _l, _c = bss.build(es, WORDS, bss.conditions())
    return out[i]["status_block"][0]["rounds"], out[i]["status_block"][0]["made"]


S.case("hand-kept", "a row the owner marked hand is never overwritten by the tool", ("7", "hand"))(_hand_kept)


def _rounds():
    return [bss.rounds_of(x)[0] for x in ("1 round/level", "1 min./level", "10 min./level", "1 hour/level (D)",
                                          "1 round", "1 minute", "24 hours", "1d4 rounds", "instantaneous",
                                          "1 round/3 levels")]


S.case("rounds", "durations in rounds (1 min = 10, 1 hour = 600, 1 day = 14400); dice / division -> ''",
       ["level", "10 * level", "100 * level", "600 * level", "1", "10", "14400", "", "", ""])(_rounds)


if __name__ == "__main__":
    sys.exit(S.run())
