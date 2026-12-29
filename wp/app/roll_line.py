"""The one look of every roll (package 95R A; the owner, 28 Dec: "what I do [[the throw]]", the hover shows the sources), without Qt:

    **Name** Short bow [[1d20+4[BAB]+3[Dex]-2[Pain] ]], crit 20 x3, confirmation +4

One press = one line; a space before the closing brackets (the sign "]" of a label would end the roll there); a part of 0 is not
said; the DC, the distance and the crit stand in words after the throw. The texts are made by roll_text.py and creature_rolls.py; this
module only knows the shape: the box, the short names of the sources, whose throw it is, and which box of a line is which roll (note /
plan: what the reading of the own result asks for, wp/app/roll_read.py)."""
import re
from contextlib import contextmanager
from typing import Any, NamedTuple

from wp.app import number_tips as nt
from wp.app.attack_words import FIXED, line_label
from wp.roll20 import page

HIT, HURT, LUCKY, OTHER = "hit", "hurt", "lucky", ""
BOLD = "**"
ONE = page.ONE                         # the first sign of a message of several lines (roll_lines.py)
JOIN = "; "
BOX = re.compile(r"\[\[(.*?) \]\]")
STAT, SOURCE_SIGN = "stat:", "source."
SHORT = {"iterative": "roll.src.iterative", "bab": "attack.line.bab"}
MOST_NAMES = 2                         # source names said in one label; the hover of the attack has all of them


class Note(NamedTuple):
    """One box of a line: what it is, and the row of the attack it belongs to."""
    kind: str
    row: Any
    text: str
    word: str = ""                     # what a damage is called ("Fire"), for the words of its result


_open = []                             # the lists of notes that are being filled (noted)


@contextmanager
def noted():
    """The notes of the boxes made inside: the presses keep them for the reading of the result."""
    notes = []
    _open.append(notes)
    try:
        yield notes
    finally:
        _open.remove(notes)


def box(formula, kind=OTHER, row=None, word=""):
    text = "[[%s ]]" % formula
    for notes in _open:
        notes.append(Note(kind, row, text, word))
    return text


def plan(text, notes):
    """The notes in the order of the boxes of the finished line; a box nobody noted = a plain one."""
    left, out = list(notes), []
    for m in BOX.finditer(text):
        found = next((n for n in left if n.text == m.group(0)), None)
        if found is not None:
            left.remove(found)
        out.append(found or Note(OTHER, None, m.group(0)))
    return tuple(out)


def boxes(text):
    return len(BOX.findall(text))


def label(tr, name, sources=()):
    """The short name of a line of an attack number: "Dex", "BAB", "Pain"; a bonus by who gives it."""
    if name in SHORT:
        return tr(SHORT[name])
    if name.startswith(STAT):
        return tr("stat_short." + name[len(STAT):])
    head, sep, _how = name.partition(":")
    if sep and tr("stat_short." + head) != "stat_short." + head:
        return tr("stat_short." + head)                   # "str:one": the hand stands in the hover
    given = [nt.row_name(tr, None, s) for s in sources if s] if name not in FIXED else []
    return ", ".join(given[:MOST_NAMES]) if given else line_label(tr, name)


def source(tr, session, row):
    """The short name of a row of the view "sources"."""
    raw = row["name"]
    if raw.startswith("stat.") and not row.get("via"):
        return tr("stat_short." + raw[len("stat."):])
    return nt.row_name(tr, session, row)


def whose(name, text):
    """The finished line: whose throw it is in bold, everything of one press in one line. A creature has said its own name."""
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    text = JOIN.join(lines)
    name = " ".join(name.replace("*", " ").split())
    return text if not name or text.startswith(BOLD) else "%s%s%s %s" % (BOLD, name, BOLD, text)
