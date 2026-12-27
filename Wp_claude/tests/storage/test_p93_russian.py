# -*- coding: ascii -*-
"""Package 93 point 3.6: no shipped entry outside spells and psionics shows a text without Cyrillic; the English words are
kept beside it (*_en). A sheet of 2026.12.26.3 learns the Russian text of its race abilities.
Run: python Wp_claude/tests/storage/test_p93_russian.py"""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import store  # noqa: E402
from wp.model import races  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import entry_fill  # noqa: E402

S = Suite("test_p93_russian")
DATA = os.path.join(HERE, "..", "..", "..", "wp", "catalog", "data")
CYR = re.compile(u"[\u0400-\u04ff]")


def entries():
    for path in glob.glob(os.path.join(DATA, "*.json")) + glob.glob(os.path.join(DATA, "*", "*.json")):
        if "spell" in path or "psion" in path:
            continue
        with io.open(path, encoding="utf-8") as f:
            for e in json.load(f).get("entries", []):
                yield e


WORDS = ("text", "desc", "description", "situational", "note", "hint", "reason", "label", "title", "effect", "when_text", "rest_note",
         "text_only")


def shown(node, at=""):
    """Every sentence of an entry that stands on the screen, at any depth: conditions of bonuses, buttons, statuses."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in WORDS and isinstance(v, str):
                yield at + "." + k, v
            else:
                for got in shown(v, at + "." + k):
                    yield got
    elif isinstance(node, list):
        for v in node:
            for got in shown(v, at):
                yield got


@S.case("cyrillic", "every shown sentence of an entry, at any depth, holds Russian words", [])
def _():
    return [(e.get("id"), at, v[:40]) for e in entries() for at, v in shown(e)
            if re.search("[A-Za-z]{3}", v) and " " in v.strip() and not CYR.search(v)]


@S.case("kept", "the English text of a translated race ability is kept: 87 of them", 87)
def _():
    return sum(1 for e in entries() if e.get("text_en") and e.get("id") != "ragmal_mana")


@S.case("old-sheet", "a sheet of 2026.12.26.3 with an English race ability gets the Russian text", True)
def _():
    now = {e["id"]: e for e in store.load_shipped("race_abilities").entries}["hold_breath"]
    old = dict(now, text=now["text_en"])
    old.pop("text_en")
    ch = Character(feats=(races.ability_feat("skerde", old, "race:skerde"),))
    return bool(CYR.search(entry_fill.fill(ch, "2026.12.26.3").feats[0].text))


@S.case("old-taken", "a taken feat, a status and a condition of a bonus of 2026.12.26.3 speak Russian; words of the player stay",
        (True, True, True, "My own words here"))
def _():
    from wp.core.effects import Effect
    from wp.model.character import Feat
    from wp.core.effects import Status
    feats = {e["id"]: e for e in store.load_shipped("feats").entries}["two_weapon_fighting"]
    status = {e["id"]: e for e in store.load_shipped("statuses").entries}["bleeding"]
    ch = Character(feats=(Feat("two_weapon_fighting", text=feats["desc_en"], effects=(Effect("save:fort", 4, situational="vs suffocation damage"),)),
                          Feat("mine", text="My own words here")),
                   statuses=(Status("s1", "x", note=status["description_en"]),))
    ch = entry_fill.fill(ch, "2026.12.26.3")
    return (bool(CYR.search(ch.feats[0].text)), bool(CYR.search(ch.feats[0].effects[0].situational)),
            bool(CYR.search(ch.statuses[0].note)), ch.feats[1].text)


@S.case("divine", "the Rejndzher prays: a new one and one of 2026.12.26.3", (True, True))
def _():
    from dataclasses import replace
    from wp.commands.class_cmds import class_info
    e = {e["id"]: e for e in store.load_shipped("classes").entries}["reindzher"]
    ch = Character(class_id="reindzher", class_info=replace(class_info(e), divine=False))
    return class_info(e).divine, entry_fill.fill(ch, "2026.12.26.3").class_info.divine


if __name__ == "__main__":
    sys.exit(S.run())
