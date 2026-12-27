"""Package 87B B-1.15: text on purpose or forgotten. Every shipped ability of a class or a race and every feat has either a
mechanic or the field text_only with a short reason; a reason stands only where there is no mechanic. The paper of the levels
of a problem is linked from the start file and the package template.
Run: python Wp_claude/tests/app/test_p87b_text.py"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

from wp.catalog import store  # noqa: E402

S = Suite("test_p87b_text")
KINDS = ("class_abilities", "race_abilities", "feats")
SAYS = {"id", "class", "race", "name", "name_en", "module", "text", "desc", "level", "option", "group", "pick", "cost",
        "sample", "min_level", "excludes", "repeatable", "ability_id", "price", "needs", "text_only", "does", "is_stance",
        "rest_note", "grants", "auto", "points", "limit", "brings", "text_en", "desc_en", "words_en"}


def works(e):
    return any(v not in (None, "", [], {}, 0) and v is not False for k, v in e.items() if k not in SAYS)


@S.case("every", "no ability and no feat without a mechanic and without the reason why", [])
def _():
    return [(k, e["id"]) for k in KINDS for e in store.load_shipped(k).entries if not works(e) and not e.get("text_only")]


@S.case("honest", "the reason stands only at an entry the program does nothing with; five words are used", ([], 5))
def _():
    es = [(k, e) for k in KINDS for e in store.load_shipped(k).entries if e.get("text_only")]
    return [(k, e["id"]) for k, e in es if works(e)], len({e["text_only"] for _k, e in es})


@S.case("paper", "PROBLEM_LEVELS.md is linked from CLAUDE.md and the package template", (True, True))
def _():
    out = []
    for p in ("CLAUDE.md", "Wp_claude/PROMPT_TEMPLATE.md"):
        with io.open(os.path.join(ROOT, *p.split("/")), encoding="utf-8") as f:
            out.append("PROBLEM_LEVELS.md" in f.read())
    return tuple(out)


if __name__ == "__main__":
    sys.exit(S.run())
