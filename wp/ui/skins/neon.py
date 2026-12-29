""""Neon" (package 97): bent lines from cyan to pink, one round and one cut corner; buttons are slanted plates; a radar behind the AC."""
import math

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainterPath, QRadialGradient

from wp.ui.skins import textures
from wp.ui.skins.base import Skin, circle, polygon
from wp.ui.skins.signs import Signs


class Neon(Signs, Skin):
    TITLE = "Tektur"
    COLORS = {"cy": "#2fe0f5", "cyd": "#1a8296", "mg": "#ff4fa3", "cell0": "#040a13", "cell1": "#081422", "wheel0": "#06101a", "wheel1": "#0c2636"}

    STATUS = {True: ("#14583f", "#0a2c20", "#5ff0a8"), False: ("#6d1f26", "#34101a", "#ff9d94")}
    YOU = "#ffffff"

    def plate_of(self, p, path, r, top, bottom, line):
        self.draw(p, path, self.across(r, (0, top), (1, bottom)))
        self.tube(p, path, line, 1.2, 0.7)

    def fly(self, p, x, y, r, turn, c):
        """Two chevrons one over the other."""
        for at in (-0.45 * r, 0.45 * r):
            self.draw(p, polygon(((x - r, y + at - turn * r * 0.45), (x, y + at + turn * r * 0.45), (x + r, y + at - turn * r * 0.45)), False), None, c, 2)

    def line_of(self, p, x, right, y):
        self.draw(p, polygon(((x, y + 3), (x + 10, y + 3), (x + 16, y - 1), (max(x + 18, right - 22), y - 1)), False), None, "cyd", 1.2)
        for i in range(3 if right - x > 44 else 0):
            at = right - 20 + i * 7
            self.draw(p, polygon(((at + 3, y - 4), (at + 6, y - 4), (at + 3, y + 2), (at, y + 2))), self.q("cy", 1 - 0.28 * i))

    def between(self, p, x, y):
        self.draw(p, polygon(((x + 2.5, y - 5), (x - 2.5, y + 5)), False), None, "cyd", 1.4)

    def locket(self, p, x, y, r):
        self.draw(p, circle(x, y, r), self.down(QRectF(x - r, y - r, 2 * r, 2 * r), (0, "#0d3146"), (1, "#050c16")))
        return r - 1

    def locket_rim(self, p, x, y, r):
        """Three arcs of light."""
        box = QRectF(x - r, y - r, 2 * r, 2 * r)
        for start, far, c, w in ((-50, 120, "cy", 2), (95, 95, "cy", 1.4), (205, 85, "mg", 2)):
            arc = QPainterPath()
            arc.arcMoveTo(box, start)
            arc.arcTo(box, start, far)
            self.tube(p, arc, c, w)

    def mark_line(self, c):
        return None

    def pointer(self, p, x, y, r):
        self.chevrons(p, x, y, r, "mg")

    def shape(self, r):
        k = 4.0 if r.width() < 30 else min(8.0, r.height() * 0.32)
        return polygon(((r.left() + k, r.top()), (r.right(), r.top()), (r.right() - k, r.bottom()), (r.left(), r.bottom())))

    def box(self, r):
        k, m = min(6.0, r.height() * 0.3), r.center().y()
        return polygon(((r.left() + k, r.top()), (r.right() - k, r.top()), (r.right(), m), (r.right() - k, r.bottom()), (r.left() + k, r.bottom()), (r.left(), m)))

    def tube(self, p, path, c, w=1.2, a=1.0):
        """A luminous line: strokes of growing width, no blur."""
        for wide, share in ((7, 0.06), (4, 0.13), (2.4, 0.25)):
            self.draw(p, path, None, self.q(c, share * a), wide)
        self.draw(p, path, None, self.q(c), w)

    def body(self, r, over=False):
        return self.across(r, (0, "#1f5a78" if over else "#17425a"), (0.5, "#17384f" if over else "#10263a"), (1, "#12273f" if over else "#0c1828"))

    def lit(self, r):
        return self.across(r, (0, "#7a1853"), (0.5, "#54103a"), (1, "#3a0c33"))

    def solid(self, r, over=False):
        return self.across(r, (0, "#a5f8ff" if over else "#7df3ff"), (0.6, "#2fdcf2"), (1, "#6fb8ff"))

    def rim(self, r):
        return self.across(r, (0, "cy"), (0.4, "control_outline"), (1, "control_outline"))

    def shine(self, p, path, r):
        self.tube(p, path, "mg", 1.5)
        if r.width() > 30:                           # a solid stripe at the left
            k = min(8.0, r.height() * 0.32)
            self.draw(p, polygon(((r.left() + k, r.top()), (r.left() + k + 4, r.top()), (r.left() + 4, r.bottom()), (r.left(), r.bottom()))), "mg")

    def knot(self, p, x, y):
        self.draw(p, polygon(((x - 6, y - 2), (x + 8, y - 2), (x + 6, y + 1.4), (x - 8, y + 1.4))), "mg")

    def plain(self, r):
        return self.q("cell0", 0.72)

    def cell(self, p, rect, st, throws):
        """A plain number stands between two brackets; one that can be thrown is a filled hexagon."""
        r = QRectF(rect).adjusted(0.8, 0.8, -0.8, -0.8)
        if throws or st.on or st.focus:
            return super().cell(p, rect, st, throws)
        p.save()
        p.setRenderHint(p.RenderHint.Antialiasing)
        self.draw(p, self.box(r), self.plain(r))
        k, m, far = min(6.0, r.height() * 0.3), r.center().y(), min(16.0, r.width() * 0.3)
        for x, turn in ((r.left(), 1), (r.right(), -1)):
            self.draw(p, polygon(((x + turn * far, r.top()), (x + turn * k, r.top()), (x, m), (x + turn * k, r.bottom()), (x + turn * far, r.bottom())), False),
                      None, "cy" if st.over else "control_outline", 1.3)
        p.restore()

    def hot(self, p, r, st):
        path = self.box(r)
        self.draw(p, path, self.down(r, (0, "#236482" if st.over else "#1b4f69"), (1, "#0c1f31")))
        self.tube(p, path, "cy", 1.3, 0.6)
        p.save()
        p.setClipPath(path)
        p.fillRect(QRectF(r.left(), r.bottom() - 2.4, r.width(), 3), self.q("cy"))       # the glowing lower line of a key
        p.restore()

    def groove(self, r):
        k = min(r.height() * 0.6, r.width() * 0.3)
        return polygon(((r.left() + k, r.top()), (r.right(), r.top()), (r.right() - k, r.bottom()), (r.left(), r.bottom())))

    def fluid(self, r, c, words):
        b = self.q(c)
        return b if words else self.across(r, (0, b.darker(160)), (1, b.lighter(112)))

    def point(self, p, x, r, c):
        k = r.height() * 0.3
        self.glow(p, x, r.center().y(), 15, r.height(), c, 0.8)
        self.draw(p, polygon(((x + k, r.top()), (x - k, r.bottom())), False), None, "#ffffff", 2)

    def gemstone(self, p, x, y, r, free, reaction, st):
        """A chevron plate, or a pink diamond for a reaction; spent = its outline."""
        c = "mg" if reaction else "cy"
        k = r * 0.45
        path = polygon(self.ring(x, y, r + 1, 4)) if reaction else polygon(((x - r, y - r * 0.9), (x + r - k, y - r * 0.9), (x + r, y), (x + r - k, y + r * 0.9), (x - r, y + r * 0.9), (x - r + k, y)))
        if not free:
            return self.draw(p, path, "tube_empty", "#5b8794", 1.1, (3, 2))
        self.draw(p, path, "#5a1440" if reaction else "#146078" if st.over else "#0f5468")
        self.tube(p, path, c, 1.5)

    def medal(self, p, x, y, r):
        self.draw(p, circle(x, y, r), self.q("#1a0716", 0.92))
        self.glow(p, x, y - r * 0.5, r * 1.3, r * 0.7, "mg", 0.4)
        box = QRectF(x - r, y - r, 2 * r, 2 * r)
        for start, far, w in ((25, 130, 2), (205, 130, 1.2)):
            arc = QPainterPath()
            arc.arcMoveTo(box, start)
            arc.arcTo(box, start, far)
            self.tube(p, arc, "mg", w, 0.8)

    # ------------------------------------------------------------ the blocks
    def desk(self, p, r):
        p.fillRect(r, self.across(r, (0, "#0a1626"), (0.55, "#05080f"), (1, "#120818")))
        self.glow(p, 60, 0, 700, 300, "#1b7f9f", 0.40)
        self.glow(p, r.width(), r.height() * 0.9, 520, 360, "mg", 0.16)
        textures.tile(p, r, "neon_honeycomb")

    def paint_sheet(self, p, r, kind):
        if kind == "plate" or self.plate:
            return self.glass(p, r)
        q = r.adjusted(1, 1, -1, -1)
        x, y, w, h = q.x(), q.y(), q.width(), q.height()
        big, x1, y1 = h > 100, q.right(), q.bottom()
        c, far, m = min(8, h / 4), min(12 if big else 9, h / 4), x + w * 0.42
        path = QPainterPath()
        path.moveTo(x + c, y)
        for px, py in ((m, y), (m + 4, y + 2.6), (m + w * 0.16, y + 2.6), (m + w * 0.16 + 4, y), (x1 - far, y)) if w > 80 else ((x1 - far, y),):
            path.lineTo(px, py)
        path.quadTo(x1, y, x1, y + far)
        for px, py in ((x1, y + h * 0.5), (x1 - 2.6, y + h * 0.5 + 5), (x1 - 2.6, y + h * 0.78), (x1, y + h * 0.78 + 5)) if big else ():
            path.lineTo(px, py)
        path.lineTo(x1, y1 - c)
        path.lineTo(x1 - c, y1)
        path.lineTo(x + far, y1)
        path.quadTo(x, y1, x, y1 - far)
        path.lineTo(x, y + c)
        path.closeSubpath()
        self.draw(p, path, self.across(q, (0, self.q("#12283c", 0.95)), (0.4, self.q("#0a1322", 0.95)), (1, self.q("#0d0c1c", 0.95))))
        p.save()
        p.setClipPath(path)
        self.glow(p, x, y, min(w * 0.8, 300), 90, "cy", 0.15)
        self.glow(p, x1, y1, min(w * 0.7, 240), 80, "mg", 0.11)
        self.radar(p, q, kind)
        p.restore()
        self.draw(p, path, None, self.across(q, (0, "cy"), (0.5, "cyd"), (1, "mg")), 1.2)
        far = min(40, h * 0.45)
        self.tube(p, polygon(((x, y + far), (x, y + c), (x + c, y), (x + far + 20, y)), False), "cy", 1.8)
        self.tube(p, polygon(((x1, y1 - far), (x1, y1 - c), (x1 - c, y1), (x1 - far - 20, y1)), False), "mg", 1.8)

    def radar(self, p, r, kind):
        if kind == "ac":
            cx, cy = r.left() + r.width() * 0.37, r.top() + r.height() * 0.57
            p.setClipRect(r.adjusted(0, 27 * self.scale, 0, 0), Qt.IntersectClip)
            g = QRadialGradient(cx, cy, 120 * self.scale)
            g.setColorAt(0, self.q("cy", 0.30))
            g.setColorAt(1, self.q("cy", 0.04))
            fan = QPainterPath()
            fan.moveTo(cx, cy)
            fan.arcTo(QRectF(cx - 170, cy - 170, 340, 340), 40, 100)
            fan.closeSubpath()
            self.draw(p, fan, g)
            for far in (26, 48, 72, 98, 126, 156):
                self.draw(p, circle(cx, cy, far * self.scale), None, self.q("cy", 0.42), 0.9)
            for a in (40, 140, 220, 320):
                b = math.radians(a)
                self.draw(p, polygon(((cx + 26 * math.cos(b), cy - 26 * math.sin(b)), (cx + 170 * math.cos(b), cy - 170 * math.sin(b))), False), None, self.q("cy", 0.4), 0.8)
        elif r.height() > 260:
            for far in (60, 72, 110):
                self.draw(p, circle(r.left() + 30, r.bottom() - 60, far), None, self.q("cy", 0.16), 1)
        elif r.width() > 500 and r.height() > 150:
            for far in (90, 104, 150):
                self.draw(p, circle(r.right() - 20, r.bottom() - 20, far), None, self.q("cy", 0.2), 1)

    def glass(self, p, r):
        """The edge of a visor."""
        q = r.adjusted(1.4, 1, -1.4, -1)
        k = 6 if q.height() < 40 else 8
        path = QPainterPath()
        path.moveTo(q.left() + k, q.top())
        path.lineTo(q.right() - k, q.top())
        path.quadTo(q.right() + 1, q.center().y(), q.right() - k, q.bottom())
        path.lineTo(q.left() + k, q.bottom())
        path.quadTo(q.left() - 1, q.center().y(), q.left() + k, q.top())
        path.closeSubpath()
        share = self.q("background_overlay").alphaF()
        self.draw(p, path, self.across(q, (0, self.q("#0a2636", share)), (0.5, self.q("#06101a", share)), (1, self.q("#0a2636", share))))
        self.draw(p, path, None, self.q("#00161c", 0.7), 3)
        self.draw(p, path, None, self.across(q, (0, "overlay_frame"), (0.6, "overlay_frame"), (1, "overlay_frame_2")), 1.3)
