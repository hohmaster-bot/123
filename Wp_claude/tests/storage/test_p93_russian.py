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


@S.case("cyrillic", "every shown text of an entry holds Russian words", [])
def _():
    return [e.get("id") for e in entries() for k in ("text", "desc", "description")
            if isinstance(e.get(k), str) and e[k].strip() and not CYR.search(e[k])]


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


if __name__ == "__main__":
    sys.exit(S.run())
