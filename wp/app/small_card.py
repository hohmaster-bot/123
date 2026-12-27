"""The small card of a number (package 93 3.3, 3.5): what the hover of a side of the AC, of an attack, of a damage says. Qt-free;
wp/ui/hover_card.py draws it, plain() is the same as words (the tests, a reader of the screen).

Card.head = the cells of the first row (the name, then the numbers, 16 px, bold); rows = Row(cells, bold): the name, then a number
for each column; notes = whole lines under them. No advice, no zero rows: who makes a card leaves them out."""
from typing import NamedTuple, Tuple

NL, GAP, NONE = "\n", "  ", "\u2014"
MINUS, DASH = "\u2212", "\u2013"


class Row(NamedTuple):
    cells: Tuple[str, ...]
    bold: bool = False


class Card(NamedTuple):
    head: Tuple[str, ...] = ()
    rows: Tuple[Row, ...] = ()
    notes: Tuple[str, ...] = ()
    more: Tuple["Card", ...] = ()      # another card under this one (the hit, then the damage)


def signed(n):
    n = int(n)
    return "+%d" % n if n >= 0 else MINUS + str(-n)


def plain(card):
    if card is None:
        return ""
    lines = [GAP.join(x for x in card.head if x)] if card.head else []
    lines += [GAP.join(x for x in r.cells if x) for r in card.rows] + list(card.notes)
    return NL.join(lines + [plain(c) for c in card.more])
