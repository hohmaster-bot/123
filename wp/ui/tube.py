"""The horizontal glass tube of a resource (package 33, UI_WISHES "Classic screen v2" points 3 and 5; package 67:
UI/DESIGN_ADDENDUM_1.md items 3, 4, 7).

Tube(resource) is a QWidget painted with QPainter: the empty part (tube_empty, always DARK), the liquid (the resource
token as a light gradient that stays 3 : 1 from the empty part), the highlight (tube_highlight, strength tube_gloss; on
the empty part only a trace of it, so it never looks like liquid), the segment ticks every `step` points (app setting
resource_segments; dark on the liquid, the outline colour on the empty part), the outline (control_outline, 3 : 1 from the
block) and, for HP, the temporary HP strip (token temp_hp) along the bottom third, segmented by 5 points, that may be
longer than the HP fill.
Style "flat" paints the same geometry without gradient and highlight (size, value and logic unchanged).
Mode "thin" (a one-line row) paints the bar in one line with its number, which stands BESIDE the bar on an opaque plate, never over the fill.
The widget is at least `hit` px high (the smallest hit area): a lower tube is drawn in its middle.
A click emits `clicked` (the value editor). Numbers come from tube_logic; colours from the theme tokens of the window.
"""
import re

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget

from wp.i18n import numbers as num
from wp.theme import contrast as ct
from wp.ui import skins
from wp.ui import tube_logic as tl

_RGBA = re.compile(r"rgba\((\d+),\s*(\d+),\s*(\d+),\s*(\d+)\)")
GLASS, FLAT, THIN = "glass", "flat", "thin"
PCT = 100.0                            # tube_gloss is a percent
ALPHA_MAX = 255
TEMP_PART = 3                          # the temp HP strip = the bottom third (UI_WISHES point 5)
LIGHTER, DARKER = ct.LIQUID            # the liquid gradient (QColor.lighter / darker factors)
EDGE = 0.5                             # half a pixel: crisp 1 px outlines
HALF = 2.0                             # a rounded end = half the height
RADIUS = 4                             # the corner radius when the theme gives none
GLOSS = 35                             # the highlight strength when the theme gives none (percent)
EMPTY_GLOSS = 5                        # the highlight of the empty part is this many times weaker
GLOSS_INSET = 2                        # the highlight band: inset from the ends (px)
GLOSS_PART = 3.0                       # the highlight band = the top third
HIT = 24                               # the smallest hit area (px) when the window gives none
PLATE_PAD, PLATE_GAP = 4, 4            # the number plate of a thin tube: its sides, its distance from the bar (px)


def color(value, default="#808080"):
    """A QColor from a token text: #rrggbb, or rgba(r, g, b, a) (qss.qt_color of #rrggbbaa)."""
    v = str(value or default)
    m = _RGBA.match(v)
    if m:
        return QColor(*[int(x) for x in m.groups()])
    c = QColor(v)
    return c if c.isValid() else QColor(default)


def gradient_ends(base):
    """(the top, the bottom) colour of the liquid of a QColor."""
    return base.lighter(LIGHTER), base.darker(DARKER)


class Tube(QWidget):
    clicked = Signal(str)

    def __init__(self, resource, token):
        super().__init__()
        self.resource, self.token = resource, token
        self.current, self.maximum, self.temp, self.step, self.temp_step = 0, 0, 0, 0, 0
        self.style_name, self.mode, self.colors = GLASS, "big", {}
        self.wanted, self.bar_height = QSize(1, 1), 1
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)

    # ------------------------------------------------------------ state from the block
    def set_values(self, current, maximum, temp=0, step=0, temp_step=0):
        self.current, self.maximum, self.temp = int(current), int(maximum or 0), int(temp or 0)
        self.step, self.temp_step = int(step or 0), int(temp_step or 0)
        self.update()

    def set_look(self, style_name, mode, colors, width, height):
        self.style_name, self.mode, self.colors = style_name, mode, dict(colors)
        self.bar_height = max(1, int(height))
        tall = max(self.bar_height, int(self.colors.get("target", HIT)))
        if mode == THIN:
            tall = max(tall, int(self.colors.get("line_caption", 0)))
        self.wanted = QSize(int(width), tall)
        self.setMaximumWidth(int(width))
        self.setFixedHeight(tall)
        self.update()

    def sizeHint(self):
        return self.wanted

    def fill(self):
        return tl.fill(self.current, self.maximum)

    def text(self):
        return num.of(self.current, self.maximum)

    # ------------------------------------------------------------ painting
    def _c(self, key):
        return color(self.colors.get(key))

    def number_font(self):
        f = QFont(self.font())
        f.setPixelSize(int(self.colors.get("font_caption", f.pixelSize())))
        return f

    def plate_rect(self):
        """The opaque plate of the number beside a thin bar; None for the other modes (the row shows the number)."""
        if self.mode != THIN:
            return None
        m = QFontMetrics(self.number_font())
        w = min(self.width(), m.horizontalAdvance(self.text()) + HALF * PLATE_PAD)
        return QRectF(self.width() - w, 0, w, self.height())

    def bar_rect(self):
        """Where the bar is drawn: the middle of the widget, left of the number plate."""
        plate, h = self.plate_rect(), min(self.bar_height, self.height())
        right = self.width() if plate is None else max(1.0, plate.left() - PLATE_GAP)
        return QRectF(0, (self.height() - h) / HALF, right, h).adjusted(EDGE, EDGE, -EDGE, -EDGE)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        r = self.bar_rect()
        if skins.now() is not None:
            return self._skin(p, r)
        radius = min(r.height() / HALF, float(self.colors.get("radius", RADIUS) or 0))
        body = QPainterPath()
        body.addRoundedRect(r, radius, radius)
        p.save()
        p.setClipPath(body)
        p.fillRect(r, self._c("tube_empty"))
        liquid = QRectF(r.x(), r.y(), r.width() * self.fill(), r.height())
        glass = self.style_name == GLASS
        brush = base = self._c(self.token)
        if glass:
            brush = QLinearGradient(liquid.topLeft(), liquid.bottomLeft())
            for at, c in zip((0.0, 1.0), gradient_ends(base)):
                brush.setColorAt(at, c)
        if liquid.width() > 0:
            p.fillRect(liquid, brush)
        if self.temp > 0:
            self._temp_strip(p, r)
        for x in tl.ticks(self.maximum, self.step):
            xx = r.x() + r.width() * x
            p.setPen(QPen(self._c("tube_segment" if xx < liquid.right() else "control_outline"), 1))
            p.drawLine(int(xx), int(r.top() + 1), int(xx), int(r.bottom() - 1))
        if glass:
            self._gloss(p, r, liquid)
        p.restore()
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(self._c("control_outline"), 1))
        p.drawRoundedRect(r, radius, radius)
        if self.mode == THIN:
            plate = self.plate_rect()
            p.fillRect(plate, self._c("surface"))
            p.setFont(self.number_font())
            p.setPen(self._c("warning" if tl.over_max(self.current, self.maximum) else "text"))
            p.drawText(plate, Qt.AlignCenter, self.text())
        p.end()

    def _skin(self, p, r):
        """The bar of the skin (package 97): the same place, value and divisions."""
        skins.now().bar(p, r, self.fill(), self.token, tl.ticks(self.maximum, self.step), extra=tl.temp_fill(self.temp, self.maximum) if self.temp > 0 else 0.0,
                        extra_ticks=tl.ticks(self.maximum, self.temp_step))
        if self.mode == THIN:
            p.setFont(self.number_font())
            p.setPen(self._c("warning" if tl.over_max(self.current, self.maximum) else "text"))
            p.drawText(self.plate_rect(), Qt.AlignCenter, self.text())
        p.end()

    def _gloss(self, p, r, liquid):
        """The glass highlight: the top third; full strength on the liquid, a trace on the empty part."""
        full = ALPHA_MAX * float(self.colors.get("tube_gloss", GLOSS) or 0) / PCT
        band = QRectF(r.x(), r.y() + 1, r.width(), r.height() / GLOSS_PART)
        split = min(max(liquid.right(), band.left()), band.right())
        p.setPen(Qt.NoPen)
        for left, right, alpha in ((band.left() + GLOSS_INSET, split, full), (split, band.right() - GLOSS_INSET,
                                                                             full / EMPTY_GLOSS)):
            if right > left:
                hi = self._c("tube_highlight")
                hi.setAlpha(int(alpha))
                p.fillRect(QRectF(left, band.top(), right - left, band.height()), hi)

    def _temp_strip(self, p, r):
        h = r.height() / TEMP_PART
        strip = QRectF(r.x(), r.bottom() - h, r.width() * tl.temp_fill(self.temp, self.maximum), h)
        p.fillRect(strip, self._c("temp_hp"))
        p.setPen(QPen(self._c("tube_segment"), 1))
        for x in tl.ticks(self.maximum, self.temp_step):
            xx = r.x() + r.width() * x
            if xx <= strip.right():
                p.drawLine(int(xx), int(strip.top()), int(xx), int(strip.bottom()))

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.resource)
        super().mouseReleaseEvent(event)
