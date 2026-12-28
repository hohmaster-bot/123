"""Package 93 3.3, 3.5: the small card of a number in the place of a tooltip: only the rows of the number, at most 472 px, after
0.3 s, never over what it belongs to; the same card at a creature, a spell and in the plate of the wheel; "-3 / -7" of a pair of
weapons stays inside its slice. Run: python Wp_claude/tests/ui/test_p93_card.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "core")]
from _runner import Suite  # noqa: E402

import _p87_kit as pk  # noqa: E402
from PySide6.QtCore import QEvent, QPoint, QRect, QSize  # noqa: E402
from PySide6.QtGui import QFontMetrics  # noqa: E402
from PySide6.QtWidgets import QApplication, QLabel  # noqa: E402

from wp.app import small_card as sc  # noqa: E402
from wp.app import number_cards as nc  # noqa: E402
from wp.app import strike_wheel as sw  # noqa: E402
from wp.ui import hover_card as hc  # noqa: E402
from wp.ui import strike_paint as sp  # noqa: E402

S = Suite("test_p93_card")
MOST = 472                             # package 94B R13: rows with numbers


def cards_of(w):
    """Every card of the attack list and of the AC block."""
    al, ac = w.blocks["combat"].attack_list, w.blocks["ac_block"]
    found = [x for ws in al.widgets.values() if isinstance(ws, dict) for x in ws.values()]
    return [c for c in (hc.card_of(x) for x in found + list(ac.cells.values()) + list(ac.modes.cells.values()) + [ac.modes]) if c]


@S.case("rows", "no zero row, no sentence, a number in every row; the head is the total; the sum of the rows of a hit = its head",
        (True, [], []))
def _():
    s, w, one, two = pk.fighter("rows", techniques=2, boost=True)
    cards = cards_of(w)
    bad = [r for c in cards for x in (c,) + c.more for r in x.rows if len(r.cells) < 2 or r.cells[-1] in ("+0", "0", "")]
    row = next(r for r in w.blocks["combat"].attack_list.rows if r["id"] and r["kind"] == "attack")
    hit = nc.hit(w.tr, row)
    number = lambda t: int(t.replace(sc.MINUS, "-"))
    wrong = [hit] if sum(number(r.cells[1]) for r in hit.rows) != number(hit.head[1]) else []
    bad = [r for r in bad if r.cells[0] not in (w.tr("card.confirm"),)]
    return len(cards) > 12, bad, wrong


@S.case("width", "every card is at most 472 px at 100 % and as high as its rows of 20 px; no letter of a number is cut", ([], []))
def _():
    s, w, one, two = pk.fighter("width", techniques=2, boost=True)
    wide, cut = [], []
    for c in cards_of(w) + [sc.Card(("Hit", "+6"), (sc.Row(("A name of a source that is much longer than the card is wide", "+12")),))]:
        h = hc.HoverCard(w, c, hc.tokens_of(w))
        if h.width() > MOST:
            wide.append((h.width(), c))
        h.show()
        pk.kit.settle()
        for x in h.findChildren(QLabel):
            if not x.wordWrap() and QFontMetrics(x.font()).horizontalAdvance(x.text()) > x.width() + 1:
                cut.append((x.text(), x.width()))
        h.close()
    return wide, cut


@S.case("place", "the first side where it fits: right of it, below it at the right edge, left in the corner; never over it",
        (("right", "below", "left"), True))
def _():
    screen, size = QRect(0, 0, 1000, 700), QSize(200, 200)
    out, free = [], True
    for avoid in (QRect(100, 100, 300, 300), QRect(700, 100, 290, 300), QRect(700, 450, 300, 250)):
        r = QRect(hc.place(size, avoid, screen), size)
        free = free and not r.intersects(avoid) and screen.contains(r)
        out.append("right" if r.left() > avoid.right() else "below" if r.top() > avoid.bottom() else "left")
    return tuple(out), free


@S.case("hover", "the mouse comes: nothing at once, the card after 0.3 s beside the block, no tooltip of Windows; it goes: the card is gone",
        (300, False, True, True, True, False))
def _():
    s, w, one, two = pk.fighter("hover")
    w.show()
    pk.kit.settle()
    block = w.blocks["ac_block"]
    cell, watch = block.cells["2"], hc.watcher()
    QApplication.sendEvent(cell, QEvent(QEvent.Enter))
    at_once = watch.shown is not None
    waits = watch.timer.isActive()
    card = watch.show()
    outside = not QRect(card.pos(), card.size()).intersects(QRect(block.mapToGlobal(QPoint(0, 0)), block.size()))
    eaten = watch.eventFilter(cell, QEvent(QEvent.ToolTip))
    QApplication.sendEvent(cell, QEvent(QEvent.Leave))
    return watch.timer.interval(), at_once, waits, outside, eaten, watch.shown is not None


@S.case("wheel", "over the large part of the wheel: the hit with the crit, under it the damage; over a small one only its own", (True, True, True))
def _():
    s, w, one, two = pk.fighter("wheel")
    m = pk.Key(w).m
    d = m.disc
    crit, got = w.tr("card.crit"), {}
    places = {"both": sw.polar((d.inner + d.big) / 2, 0)}
    places.update({p: sw.polar((d.big + d.halves) / 2, sum(x) / 2) for p, x in sw.half_spans(d, 0, m.cells[0]).items()})
    from PySide6.QtCore import QPointF
    for part, (x, y) in places.items():
        m.moved = True
        m.point(m.centre + QPointF(x, y))
        got[part] = m.number_card()
    heads = {k: [c.head[0] for c in (v,) + v.more if c.head] for k, v in got.items()}
    hit, hurt = w.tr("attack.what.hit"), w.tr("attack.what.damage")
    has = {k: any(r.cells[0] == crit for c in (v,) + v.more for r in c.rows) for k, v in got.items()}
    m.cancel()
    return heads["both"] == [hit, hurt], heads["hit"] == [hit] and heads["hurt"] == [hurt], has == {"both": True, "hit": True, "hurt": False}


@S.case("pair", "\"-3 / -7\" stands inside its slice at every place of the wheel, with 3 to 8 cells and at every size of the wheel", [])
def _():
    s, w, one, two = pk.fighter("pair")
    m, bad = pk.Key(w).m, []
    text = "%s3 / %s7" % (sc.MINUS, sc.MINUS)
    for scale in (0.8, 1.0, 1.25):
        for n in range(3, 9):
            d = m.disc = sw.Disc(scale, n)
            for i in range(n):
                for part, span in sw.half_spans(d, i, m.cells[0]).items():
                    c, wide, lines = sp.word_place(m, d.big, d.halves, span, text)
                    f = sp._font(m)
                    high = QFontMetrics(f).height() * len(lines)
                    f.setPixelSize(sp._least(m))
                    need = max(QFontMetrics(f).horizontalAdvance(x) for x in lines)
                    if need > wide or not sp._holds(m, d.big, d.halves, span, c, wide, high):
                        bad.append((scale, n, i, part, need, wide))
    m.cancel()
    return bad


if __name__ == "__main__":
    sys.exit(S.run())
