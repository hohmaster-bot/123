"""The signs of package 101: a sword = a free action, a shield = a free reaction (A6), a cross = take it off (B2). Only drawings."""
from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainterPath, QPen, QPolygonF

SIDE = 14.0                            # the drawings are made in a square of 14


def sword(p, r, color):
    side = r.width() / SIDE
    at = lambda a, b: QPointF(r.x() + a * side, r.y() + b * side)            # noqa: E731
    p.setPen(Qt.NoPen)
    p.setBrush(color)
    p.drawPolygon(QPolygonF([at(13.4, 0.6), at(12.9, 3.4), at(6.2, 10.1), at(3.9, 7.8), at(10.6, 1.1)]))
    p.setPen(QPen(color, 1.7 * side, Qt.SolidLine, Qt.FlatCap))
    p.drawLine(at(1.9, 7.4), at(6.6, 12.1))
    p.drawLine(at(3.9, 10.1), at(0.9, 13.1))


def cross(p, r, color):
    p.setPen(QPen(color, max(1.4, r.width() / 5), Qt.SolidLine, Qt.RoundCap))
    p.drawLine(r.topLeft(), r.bottomRight())
    p.drawLine(r.topRight(), r.bottomLeft())


def shield(p, r, color):
    side = r.width() / SIDE
    at = lambda a, b: QPointF(r.x() + a * side, r.y() + b * side)            # noqa: E731
    path = QPainterPath(at(7, 0.6))
    path.lineTo(at(12.6, 2.8))
    path.cubicTo(at(12.6, 8.7), at(10.4, 11.8), at(7, 13.7))
    path.cubicTo(at(3.6, 11.8), at(1.4, 8.7), at(1.4, 2.8))
    path.closeSubpath()
    p.setPen(Qt.NoPen)
    p.setBrush(color)
    p.drawPath(path)
