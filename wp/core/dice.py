"""Status damage dice (RULES/combat.md "Dice: who rolls", D41; package 44 P3, owner decision 4).

The program never rolls dice except the per-tick damage of a status (Status.per_tick_dice, e.g. "1d4", "2d6+1") and
the chance in per cent at the end of a mission (package 84 B).
Every roll goes through ONE injectable random source (`using`), so tests are exact (a fake roller or a fixed seed).
Text forms: "NdM", "dM" (= 1dM), "NdM+K", "NdM-K"; spaces allowed; N >= 1, M >= 1. A total below 0 counts as 0.
"""
import contextlib
import random
import re
from dataclasses import dataclass
from typing import Tuple

_TEXT = re.compile(r"^\s*(?P<n>\d*)\s*[dD]\s*(?P<m>\d+)\s*(?:(?P<sign>[+-])\s*(?P<k>\d+))?\s*$")
_TERM = re.compile(r"(?<![\w.])\d*[dD]\d+(?![\w.])")
_WHOLE = re.compile(r"^-?[0-9]+$")
_SOURCE = [random.SystemRandom()]     # package 84 B: the system's randomness, offline
PERCENT = 100


class DiceError(ValueError):
    """Bad dice text."""


@dataclass(frozen=True)
class Dice:
    count: int
    size: int
    bonus: int = 0


@dataclass(frozen=True)
class Roll:
    text: str
    dice: Tuple[int, ...]
    total: int


def parse(text):
    """Dice of a text; DiceError on a bad text."""
    m = _TEXT.match(str(text or ""))
    if not m:
        raise DiceError("bad dice text %r (use NdM, NdM+K or NdM-K)" % (text,))
    count = int(m.group("n")) if m.group("n") else 1
    size = int(m.group("m"))
    if count < 1 or size < 1:
        raise DiceError("bad dice text %r (N and M must be 1 or more)" % (text,))
    bonus = int(m.group("k") or 0) * (-1 if m.group("sign") == "-" else 1)
    return Dice(count, size, bonus)


def split(text):
    """(the dice, the rest) of a number written with ONE added die: "1d10 + level" -> ("1d10", "level"), "1d6+2" -> ("1d6", 2);
    no such die = ("", the text as it was)."""
    s, depth = str(text), 0
    for m in _TERM.finditer(s):
        depth = s[:m.start()].count("(") - s[:m.start()].count(")")
        before, after = s[:m.start()].strip(), s[m.end():].strip()
        if depth or before[-1:] in tuple("-*/") or after[:1] in tuple("*/"):
            continue
        before = before[:-1].strip() if before.endswith("+") else before
        after = after[1:].strip() if after.startswith("+") else after
        rest = before + ("+" if before and after and not after.startswith("-") else "") + after
        return m.group().strip(), int(rest) if _WHOLE.match(rest) else rest or 0
    return "", text


def times(text, n):
    """The dice of a text taken n times ("1d4+1", 3 -> "3d4+3"); a text that is no dice stays as it is."""
    if n == 1 or not valid(text):
        return text
    d = parse(text)
    bonus = d.bonus * n
    return "%dd%d" % (d.count * n, d.size) + ("%+d" % bonus if bonus else "")


def valid(text):
    try:
        parse(text)
        return True
    except DiceError:
        return False


def roll(text):
    """Roll the dice of a text through the one random source; the total never goes below 0."""
    d = parse(text)
    dice = tuple(int(_SOURCE[0].randint(1, d.size)) for _ in range(d.count))
    return Roll(str(text).strip(), dice, max(0, sum(dice) + d.bonus))


def d100():
    """1..100 through the one random source (the chance at the end of a mission)."""
    return int(_SOURCE[0].randint(1, PERCENT))


@contextlib.contextmanager
def using(source):
    """Roll with `source` (any object with randint(a, b), e.g. random.Random(seed) or a fake) inside the block."""
    old = _SOURCE[0]
    _SOURCE[0] = source
    try:
        yield source
    finally:
        _SOURCE[0] = old


def line(sid, r):
    """The journal text of one roll: "<status id> 2d6+1 = 8 (2, 5)"."""
    return "%s %s = %d (%s)" % (sid, r.text, r.total, ", ".join(str(x) for x in r.dice))
