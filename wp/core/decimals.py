"""Numbers with a fraction on the sheet (package 72 E, owner 2026-12-17): the weight in balks and the money.

number(v) -> the value as it is stored: exact (3 / 20 = 0.15), a whole one as an int; refuses NaN and infinity.
tidy(v) -> the value as it is added up, compared and shown: at most PLACES decimals, a whole one without a fraction.
price(v) -> the same for money, rounded up from half.
parse(text) -> the typed number ("12", "0,15", "-3", "1 200"), or None = not one."""
import math
import re
from decimal import ROUND_HALF_UP, Decimal

PLACES, EXACT = 2, 9
_TYPED = re.compile(r"^[-+]?\d+([.]\d+)?$")


def number(v):
    v = v if isinstance(v, int) else float(v)
    if not math.isfinite(v):
        raise ValueError("not a finite number: %r" % (v,))
    return int(v) if v == int(v) else v


def tidy(v):
    return number(round(number(v), PLACES))


def price(v):
    """A price, money (package 94 C10): the one rounding, up from half: 0.075 = 0.08. EXACT cuts the dust of a float first."""
    v = Decimal(str(round(number(v), EXACT)))
    return number(float(v.quantize(Decimal(1).scaleb(-PLACES), ROUND_HALF_UP)))


def parse(text):
    t = re.sub(r"\s", "", str(text)).replace("\u2212", "-").replace(",", ".")
    return number(float(t) if "." in t else int(t)) if _TYPED.match(t) else None
