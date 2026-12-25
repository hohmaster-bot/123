"""Package 91, point 4 (Q628). The words of the makers of the data are in no text a player reads; a copy in an old file loses
them. Run: python Wp_claude/tests/model/test_p91_texts.py"""
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from dataclasses import replace  # noqa: E402

from _runner import Suite  # noqa: E402

from wp.catalog import maker_words as mw  # noqa: E402
from wp.core.effects import Status  # noqa: E402
from wp.model.character import Character  # noqa: E402
from wp.storage import character_io as cio  # noqa: E402

S = Suite("test_p91_texts")
WP = os.path.join(HERE, "..", "..", "..", "wp")
SEED = "\u0421\u0435\u043c\u044f, \u0430\u0432\u0442\u043e\u0440 \u0437\u0430\u043f\u043e\u043b\u043d\u0438\u0442. OGL (Pathfinder 1e, x Dazed): "
AUTO = "[\u0430\u0432\u0442\u043e, \u043f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c] "
# what a player must not read: the seed, "auto, check", the licence, a package, a question, a paper of the project, the owner
BAD = re.compile(r"\u0421\u0435\u043c\u044f, \u0430\u0432\u0442\u043e\u0440|\u0430\u0432\u0442\u043e\u0440 (?:\u0437\u0430\u043f\u043e\u043b\u043d\u0438\u0442|\u0432\u043f\u0438\u0448\u0435\u0442)|\u0430\u0432\u0442\u043e, \u043f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c|\bOGL\b|TODO"
                 r"|\b[\u041f\u043f]\u0430\u043a\u0435\u0442\u0430? \d+|\b[Pp]ackage \d+|\bQ\d{2,3}\b|\b[a-z_]+\.md\b|\u0432\u043b\u0430\u0434\u0435\u043b\u0435\u0446\)|\(owner")
FIELD = re.compile(r"\b[a-z]+(?:_[a-z0-9]+)+\b")          # an id or an English field name of the data
# every other string is a word for the program (an id, a formula, "needs"): only the words of the makers are looked for in it
KEYS = ("text", "note", "book", "situational", "name", "name_en", "reason", "hint", "desc", "description", "notes")


def shown(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in KEYS and isinstance(v, str):
                yield v
            else:
                yield from shown(v)
    elif isinstance(x, list):
        for v in x:
            yield from shown(v)


@S.case("catalog", "no text, note, name or book of a shipped entry and of its source has a word of the makers or a field name", [])
def _():
    out = []
    for f in sorted(glob.glob(os.path.join(WP, "catalog", "data", "**", "*.json"), recursive=True)):
        data = json.load(io.open(f, encoding="utf-8"))
        if not isinstance(data, dict):
            continue
        rows = list(data.get("entries") or ()) + [data.get("source") or {}] + list(data.get("modules") or ())
        out += ["%s: %s" % (os.path.basename(f), s[:60]) for e in rows for s in shown(e) if BAD.search(s) or FIELD.search(s)]
    return out


@S.case("words", "no text of the window has them either, in both languages", [])
def _():
    out = []
    for lang in ("ru", "en"):
        data = json.load(io.open(os.path.join(WP, "i18n", lang + ".json"), encoding="utf-8"))
        out += [k for k, s in data.items() if isinstance(s, str) and not k.startswith("_") and BAD.search(s)]
    return out


@S.case("clean", "the rules by hand; an ordinary text stays", ("Can not act.", "Align weapon", "A (like B)", "Aura: +1", "a book (2 parts)"))
def _():
    return (mw.clean(SEED + "can not act."), mw.clean(AUTO + "Align weapon"), mw.clean("A (like B, Q359)"),
            mw.clean("Aura (\u043f\u0430\u043a\u0435\u0442 53, Q383): +1"), mw.clean("a book (2 parts)"))


@S.case("old file", "a status taken by 2026.12.25.5 loses the words when the file is read; a file of the present version is not touched",
        ("Can not act.", True))
def _():
    ch = replace(Character(), statuses=(Status("Dazed", "dazed", note=SEED + "can not act."),))
    data = json.loads(cio.dumps(ch))
    old = json.dumps(dict(data, app="2026.12.25.5"))
    new = json.dumps(dict(data, app=mw.SINCE))
    try:
        kept = cio.loads(new).statuses[0].note
    except cio.NewerFile as e:                 # while the program itself is still older
        kept = e.character.statuses[0].note
    return cio.loads(old).statuses[0].note, kept.startswith(SEED)


@S.case("help", "the licence and the sources stand in the files of the Help", (True, True))
def _():
    def read(n):
        return io.open(os.path.join(WP, "legal", n), encoding="utf-8").read()
    return "COPYRIGHT NOTICE" in read("OGL.txt"), all(w in read("DATA.txt") for w in ("Paizo", "Wizards of the Coast", "psionicPowers"))


if __name__ == "__main__":
    sys.exit(S.run())
