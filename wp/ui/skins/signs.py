"""The small signs every skin draws in its own way (package 100, from the drawings of the skins): a good or a bad status, the line behind a
heading, the sign between two words of the menu, the round portrait, the marks of the resources, the arrow in the middle of the AC."""
from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPainterPath

from wp.ui.skins.base import circle, polygon

LEAST_TAIL = 24                        # px: a shorter line behind a heading is not drawn
MARKS = {"hp": "circle", "bp": "triangle", "balance": "triangle", "energy": "triangle", "spirit": "rhombus", "mana": "square"}      # the rest: hollow
GOOD_UP, BAD_DOWN = -1, 1


def fan(x, y, r, turn):
    """A small triangle: turn -1 = up, 1 = down."""
    return polygon(((x - r, y - turn * r * 0.78), (x + r, y - turn * r * 0.78), (x, y + turn * r * 0.89)))


class Signs:
    """Mixed into Skin. STATUS = {good: (top, bottom, the line)}."""
    STATUS = {True: ("#2c6a50", "#17402f", "#8fd9ac"), False: ("#84332d", "#4c1b1a", "#f39a90")}
    BETWEEN, POINTER, YOU = "frame", ("#fff3cc", "#b98a3a"), "frame_hi"

    # ------------------------------------------------------------ statuses
    def status(self, p, rect, good, st):
        """A good status is green with an arrow up, a bad one red with an arrow down; the words are drawn by the widget."""
        p.save()
        p.setRenderHint(p.RenderHint.Antialiasing)
        r = QRectF(rect).adjusted(0.8, 0.8, -0.8, -0.8)
        top, bottom, line = self.STATUS[good]
        path = self.shape(r)
        light = 118 if st.over or st.down else 100
        self.plate_of(p, path, r, self.q(top).lighter(light), self.q(bottom).lighter(light), line)
        self.fly(p, r.left() + 12.5 * self.scale, r.center().y(), 4.5 * self.scale, GOOD_UP if good else BAD_DOWN, line)
        if st.focus:
            self.draw(p, self.shape(r.adjusted(0.3, 0.3, -0.3, -0.3)), None, "focus_ring", 2)
        p.restore()

    def plate_of(self, p, path, r, top, bottom, line):
        self.draw(p, path, self.down(r, (0, top), (1, bottom)), line, 1.1)

    def fly(self, p, x, y, r, turn, c):
        self.draw(p, fan(x, y, r, turn), c)

    # ------------------------------------------------------------ headings and the menu
    def tail(self, p, x, right, y):
        """The line with its ornament from the end of a heading to the edge."""
        if right - x < LEAST_TAIL:
            return
        p.save()
        p.setRenderHint(p.RenderHint.Antialiasing)
        self.line_of(p, x, right, y)
        p.restore()

    def line_of(self, p, x, right, y):
        self.gem(p, x + 3, y, 2.2, "frame")
        r = QRectF(x + 8, y - 0.4, right - x - 8, 0.9)
        p.fillRect(r, self.across(r, (0, "frame"), (1, self.q("frame", 0))))

    def between(self, p, x, y):
        """Between two words of the menu."""
        self.draw(p, circle(x, y, 1.6), self.BETWEEN)

    # ------------------------------------------------------------ the portrait
    def locket(self, p, x, y, r):
        """The ground under the face."""
        box = QRectF(x - r, y - r, 2 * r, 2 * r)
        self.glow(p, x, y, r * 1.4, r * 1.4, "frame", 0.3)
        self.draw(p, circle(x, y, r), self.down(box, (0, "#2c4570"), (1, "#080f1b")))
        return r

    def locket_rim(self, p, x, y, r):
        box = QRectF(x - r, y - r, 2 * r, 2 * r)
        self.draw(p, circle(x, y, r), None, self.rim(box), 2)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            self.gem(p, x + r * a, y + r * b, 2.8)

    # ------------------------------------------------------------ the marks of the resources
    def mark(self, p, rect, kind, color):
        """A circle, a triangle, a rhombus, a square; a class resource = a hollow rhombus."""
        p.save()
        p.setRenderHint(p.RenderHint.Antialiasing)
        r = QRectF(rect)
        x, y, s, form = r.center().x(), r.center().y(), min(r.width(), r.height()) / 2 - 0.6, MARKS.get(kind, "")
        c, box = self.q(color), r
        rhombus = polygon(((x, y - s), (x + s, y), (x, y + s), (x - s, y)))
        path = {"circle": circle(x, y, s), "triangle": polygon(((x, y - s), (x + s, y + s * 0.8), (x - s, y + s * 0.8))), "rhombus": rhombus,
                "square": polygon(((x - s * 0.88, y - s * 0.88), (x + s * 0.88, y - s * 0.88), (x + s * 0.88, y + s * 0.88), (x - s * 0.88, y + s * 0.88)))}.get(form)
        if path is None:
            self.draw(p, rhombus, None, c, 1.8)
        else:
            self.draw(p, path, self.down(box, (0, c.lighter(130)), (1, c.darker(135))), self.mark_line(c), 0.8)
        p.restore()

    def mark_line(self, c):
        return self.q("frame_hi")

    # ------------------------------------------------------------ the middle of the AC
    def pointer(self, p, x, y, r):
        """The arrow over "You": two halves, the left one in the light."""
        top, wing, low, back = y - r * 0.86, r * 0.42, y - r * 0.1, y - r * 0.28
        self.draw(p, polygon(((x, top), (x + wing, low), (x, back))), self.POINTER[1])
        self.draw(p, polygon(((x, top), (x - wing, low), (x, back))), self.POINTER[0])

    def chevrons(self, p, x, y, r, c):
        for i, a in ((0, 1.0), (r * 0.25, 0.6)):
            top = y - r * 0.92 + i
            path = QPainterPath(QPointF(x, top))
            for dx, dy in ((0.45, 0.38), (0.45, 0.53), (0, 0.15), (-0.45, 0.53), (-0.45, 0.38)):
                path.lineTo(x + r * dx, top + r * dy)
            path.closeSubpath()
            self.draw(p, path, self.q(c, a))
