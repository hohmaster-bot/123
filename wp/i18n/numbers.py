"""Numbers on the screen (package 67, UI/DESIGN_ADDENDUM_1.md item 5): the minus sign is U+2212, as wide as the plus, never
a hyphen. Only for texts the player READS; what is typed, stored or written to the journal keeps the ASCII "-".

plain(n) -> "5", "(minus)5"; signed(n) -> "+5", "(minus)5", "+0"; of(a, b) -> "5 / 12"; read(text) -> the text with an
ASCII minus (a typed or copied U+2212 is understood); pretty(text) -> every minus before a digit drawn as U+2212.
"""
import re

MINUS = "\u2212"
_BEFORE_DIGIT = re.compile(r"(?<![\w\u2212-])-(?=\d)")


def plain(n):
    return ("%d" % n).replace("-", MINUS)


def signed(n):
    return ("%+d" % n).replace("-", MINUS)


def of(a, b):
    return "%s / %s" % (plain(a), plain(b))


def read(text):
    return str(text).replace(MINUS, "-")


def pretty(text):
    return _BEFORE_DIGIT.sub(MINUS, str(text))
