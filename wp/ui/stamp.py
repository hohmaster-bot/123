"""The stamp of a brand (package 84 A4), drawn by the program: five forms, nine colours of the theme (stamp_<color>),
always a thin dark outline; "" = the grey of 'two brands'. On a picture it sits in a corner, a third of the side."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap, QPolygonF

from wp.theme import contrast as ct

LEAST = 12                  # the smallest stamp on a picture, px (UI: five forms can still be told apart)
THIRD = 3                   # a stamp on a picture is a third of its side (package 84 A4)
EDGE = 1.2                  # the outline, px (UI)


def _star(box):
    c, r = box.center(), box.width() / 2
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = math.radians(-90 + 36 * i)
        pts.append(QPointF(c.x() + rad * math.cos(a), c.y() + rad * math.sin(a)))
    return QPolygonF(pts)


def path(form, box):
    out = QPainterPath()
    if form == "triangle":
        out.addPolygon(QPolygonF([QPointF(box.center().x(), box.top()), box.bottomRight(), box.bottomLeft()]))
    elif form == "square":
        out.addRect(box.adjusted(box.width() * 0.07, box.width() * 0.07, -box.width() * 0.07, -box.width() * 0.07))
    elif form == "rhombus":
        c = box.center()
        out.addPolygon(QPolygonF([QPointF(c.x(), box.top()), QPointF(box.right(), c.y()),
                                  QPointF(c.x(), box.bottom()), QPointF(box.left(), c.y())]))
    elif form == "star":
        out.addPolygon(_star(box.adjusted(-box.width() * 0.04, 0, box.width() * 0.04, box.width() * 0.08)))
    else:
        out.addEllipse(box)
    out.closeSubpath()
    return out


def colors(toks, color):
    """(fill, outline) of a stamp in the colours of the theme; color "" = grey."""
    fill = toks.get("stamp_" + color, toks.get("muted", "#808080")) if color else toks.get("muted", "#808080")
    edge = min((toks.get("text", "#000000"), toks.get("background", "#000000")), key=ct.luminance)
    return fill, edge


def draw(painter, box, sign, toks):
    """sign = (form, color)."""
    fill, edge = colors(toks, sign[1])
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor(edge), EDGE)
    pen.setJoinStyle(Qt.MiterJoin)
    painter.setPen(pen)
    painter.setBrush(QColor(fill))
    painter.drawPath(path(sign[0], QRectF(box).adjusted(EDGE / 2, EDGE / 2, -EDGE / 2, -EDGE / 2)))
    painter.restore()


def pixmap(sign, toks, side):
    pm = QPixmap(side, side)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    draw(p, QRectF(0, 0, side, side), sign, toks)
    p.end()
    return pm


def corner_box(box, left=False):
    """The place of the stamp on a picture: the lower right corner (the quick panel: lower left), a third of the side."""
    side = max(LEAST, min(box.width(), box.height()) / THIRD)
    x = box.left() if left else box.right() - side
    return QRectF(x, box.bottom() - side, side, side)


def on_picture(pm, sign, toks):
    """The picture with its stamp; no sign or no picture: as it is."""
    if not sign or pm is None or pm.isNull():
        return pm
    out = QPixmap(pm)
    p = QPainter(out)
    ratio = out.devicePixelRatio() or 1.0
    draw(p, corner_box(QRectF(0, 0, out.width() / ratio, out.height() / ratio)), sign, toks)
    p.end()
    return out


def beside(pm, sign, toks, side):
    """A small picture of a list with the stamp beside it (2 x side wide); without a stamp the room stays empty."""
    out = QPixmap(side * 2, side)
    out.fill(Qt.transparent)
    p = QPainter(out)
    if pm is not None and not pm.isNull():
        p.drawPixmap(0, 0, pm)
    if sign:
        draw(p, QRectF(side + 1, 1, side - 2, side - 2), sign, toks)
    p.end()
    return out
