"""The miss chance on the hero (package 95R C4; the owner: a button, never counted in a damage or the AC), without Qt: the effect
"miss_chance" N of a status or a thing. The largest one counts. An enemy has hit: the d100 is thrown, 1..N = he missed all the same."""
from wp.app import roll_line as rl
from wp.app import roll_lines as rls
from wp.app import roll_text as rt
from wp.model import sheet_targets as stg
from wp.rules_data import rules as rd

TARGET = "miss_chance"


def best(session):
    """(N, whose it is: the note of the effect) or None."""
    ch = session.character
    if ch is None:
        return None
    with rd.using(ch):
        found = [(int(n), note) for _src, n, note in stg.entries(ch, TARGET) if int(n) > 0]
        return max(found, key=lambda x: x[0]) if found else None


def text(tr, n, fmt=rt.LINES):
    """"Miss chance 20 % [[1d100 ]], 1-20 a miss, 21-100 a hit"."""
    top = int(rd.const("dice.d100_faces"))
    words = tr("miss_chance.words", n=n, m=n + 1, top=top)
    name, die = tr("miss_chance.button", n=n), "1d%d" % top
    if fmt == rt.LINES:
        return rls.joined((rt._roll(die, name, "", fmt), rls.said(words)))
    if fmt == rt.LABELS:
        return "%s %s, %s" % (name, rl.box(die), words)
    return rt._roll(die, rt.clean(name), words)
