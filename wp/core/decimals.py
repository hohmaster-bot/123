"""Numbers with a fraction on the sheet (package 72 E, owner 2026-12-17): the weight in balks and the money.

number(v) -> the value as it is stored: exact (3 / 20 = 0.15), a whole one as an int; refuses NaN and infinity.
tidy(v) -> the value as it is added up, compared and shown: at most PLACES decimals, a whole one without a fraction.
parse(text) -> the typed number ("12", "0,15", "-3", "1 200"), or None = not one."""
import math
import re

PLACES = 2
_TYPED = re.compile(r"^[-+]?\d+([.]\d+)?$")


def number(v):
    v = v if isinstance(v, int) else float(v)
    if not math.isfinite(v):
        raise ValueError("not a finite number: %r" % (v,))
    return int(v) if v == int(v) else v


def tidy(v):
    return number(round(number(v), PLACES))


def parse(text):
    t = re.sub(r"\s", "", str(text)).replace("\u2212", "-").replace(",", ".")
    return number(float(t) if "." in t else int(t)) if _TYPED.match(t) else None
