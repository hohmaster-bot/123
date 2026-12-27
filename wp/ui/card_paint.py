"""The small card of a number painted on the plate beside a wheel (package 93 3.5): the same rows as wp/ui/hover_card.py, for a window
that draws itself. menu = a RadialMenu (its fonts, colours and scale)."""
from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import QFontMetrics

from wp.theme import qss

SIZES = qss.load_shell()["cards"]
ROOM = 100000                          # px: "as high as the text is"
LEAST = 40                             # px of a name


def _fonts(menu):
    head = menu._font("label", True)
    head.setPixelSize(int(SIZES["card_head"] * menu.scale))
    return head, menu._font("body", False), menu._font("body", True), menu._font("caption")


def _cards(card):
    return (card._replace(more=()),) + tuple(card.more)


def _note(menu, text, width):
    return QFontMetrics(menu._font("caption")).boundingRect(QRect(0, 0, int(width), ROOM), Qt.TextWordWrap, text).height()


def height(menu, card, width):
    row = int(SIZES["card_row"] * menu.scale)
    return sum(row * (bool(c.head) + len(c.rows)) + sum(_note(menu, x, width) for x in c.notes) for c in _cards(card))


def paint(menu, p, rect, card):
    row, y = int(SIZES["card_row"] * menu.scale), rect.y()
    head, plain, bold, small = _fonts(menu)
    ink = menu._color("text")
    for c in _cards(card):
        lines = ([(c.head, head, head)] if c.head else []) + [(r.cells, bold if r.bold else plain, bold) for r in c.rows]
        for cells, first, others in lines:
            right = rect.right()
            p.setPen(ink)
            for text in reversed(cells[1:]):
                wide = QFontMetrics(others).horizontalAdvance(text)
                p.setFont(others)
                p.drawText(QRectF(right - wide, y, wide + 1, row), Qt.AlignRight | Qt.AlignVCenter, text)
                right -= wide + SIZES["card_gap"] * menu.scale
            p.setFont(first)
            room = max(LEAST, int(right - rect.x()))
            p.drawText(QRectF(rect.x(), y, room, row), Qt.AlignLeft | Qt.AlignVCenter,
                       QFontMetrics(first).elidedText(cells[0], Qt.ElideRight, room))
            y += row
        p.setFont(small)
        for text in c.notes:
            high = _note(menu, text, rect.width())
            p.drawText(QRectF(rect.x(), y, rect.width(), high), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, text)
            y += high
