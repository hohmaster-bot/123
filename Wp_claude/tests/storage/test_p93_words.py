# -*- coding: ascii -*-
"""Package 93 point 3.4: one kind of bonus has one word in every table of the screen (the names of the owner's combat
document). Run: python Wp_claude/tests/storage/test_p93_words.py"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

S = Suite("test_p93_words")
TABLES = ("ladder.layer.", "layer.", "btype.")
KINDS = ("size", "dodge", "insight", "morale", "competence", "luck", "circumstance", "deflection", "shield", "armor", "natural")
JOINED = ("layer.armor", "layer.dodge")             # one line for two things: "armor / parry", "Dex and dodge"


def words(lang):
    with io.open(os.path.join(HERE, "..", "..", "..", "wp", "i18n", lang + ".json"), encoding="utf-8") as f:
        return json.load(f)


@S.case("one-word", "each kind of bonus has one word in the ladder, the sources and the effect form, in both languages", [])
def _():
    out = []
    for lang in ("ru", "en"):
        d = words(lang)
        for kind in KINDS:
            got = sorted({d[t + kind] for t in TABLES if t + kind in d and t + kind not in JOINED})
            if len(got) != 1:
                out.append((lang, kind, len(got)))
    return out


@S.case("old-words", "the old names of these bonuses are in no screen text", [])
def _():
    # ozarenie, prozrenie, prirodn* bron* / dospeh*
    old = ("\u043e\u0437\u0430\u0440\u0435\u043d\u0438", "\u043f\u0440\u043e\u0437\u0440\u0435\u043d\u0438",
           "\u043f\u0440\u0438\u0440\u043e\u0434\u043d\u0430\u044f \u0431\u0440\u043e\u043d", "\u043f\u0440\u0438\u0440\u043e\u0434\u043d\u044b\u0439 \u0434\u043e\u0441\u043f\u0435\u0445",
           "\u043f\u0440\u0438\u0440\u043e\u0434\u043d\u043e\u0433\u043e \u0434\u043e\u0441\u043f\u0435\u0445")
    return sorted(k for k, v in words("ru").items() if any(w in v.lower() for w in old))


if __name__ == "__main__":
    sys.exit(S.run())
