"""Package 100 (queue task 80, A4; Q712 yes): a status is good, bad or neutral. ASCII only.
Run: python Wp_claude/tests/model/test_p100_tone.py"""
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import ROOT, Suite  # noqa: E402

from wp.catalog import convert, store  # noqa: E402
from wp.core import effects as ef  # noqa: E402
from wp.model import status_kinds as sk  # noqa: E402
from wp.model.character import Character  # noqa: E402

S = Suite("test_p100_tone")
SHIPPED = {e["id"]: e for e in store.load_shipped("statuses").entries}


def tone(st):
    return sk.tone_of(Character(), st)


def taken(eid):
    return convert.status_from_entry(SHIPPED[eid])


@S.case("task", "Bless is good, sickened is bad, a poison made by the form is bad", ("good", "bad", "bad"))
def _():
    with open(os.path.join(ROOT, "wp", "app", "data", "forms.json"), encoding="utf-8") as f:
        poison = json.load(f)["views"]["poison"]["preset"]
    return tone(taken("spellhand_bless")), tone(taken("sickened")), tone(ef.Status("P", **poison))


@S.case("neutral", "a timer, a switch of the damage, an own status that says nothing are neutral", ["neutral"] * 3)
def _():
    return [tone(x) for x in (ef.Status("T", kind="timer"), ef.Status("S", kind="buff", strike={"mult": 2}), ef.Status("O"))]


@S.case("said", "what is chosen in the form wins over the kind", ("neutral", "good"))
def _():
    return tone(ef.Status("B", kind="buff", tone="neutral")), tone(ef.Status("D", kind="debuff", tone="good"))


@S.case("old", "an old hero: a status taken before the field asks the catalog", ("good", "bad"))
def _():
    return tuple(tone(replace(taken(i), tone="")) for i in ("rage", "bleeding"))


@S.case("all", "every shipped status with effects says what it is", [])
def _():
    return [i for i, e in SHIPPED.items() if not e.get("kind") and not e.get("tone")]


if __name__ == "__main__":
    sys.exit(S.run())
