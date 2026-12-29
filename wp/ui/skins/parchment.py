""""Parchment" (package 97): sheets with a torn edge on a wooden desk and light from under them; what works is a spell: capsules with rings,
dark glowing cells, a spell circle behind the AC. Lite is no paper but glass with light in it (the owner: magic like the future)."""
import math
import random

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainterPath

from wp.ui.skins import textures
from wp.ui.skins.base import Skin, circle, polygon, rounded
from wp.ui.skins.signs import Signs

SEED = 100                             # the same block always has the same edge
STEP = 4.5                             # px between two points of the torn edge
FAR = 4.0                              # px: the edge never comes further in


class Parchment(Signs, Skin):
    TITLE = "Marck Script"
    COLORS = {"mag": "#ffc068", "magi": "#b4560f", "night": "#1d0f0a", "inkc": "#3d2410", "red": "#6d100c", "cell0": "#f6e8c2", "cell1": "#efdcae",
              "wheel0": "#170d10", "wheel1": "#33180f"}

    STATUS = {True: ("#1f5a38", "#123420", "#8fe0a8"), False: ("#6a2038", "#3a0f1f", "#ff9d94")}
    BETWEEN, POINTER, YOU = "mag", ("#ffe2a8", "#d9822b"), "#ffe6b4"

    def plate_of(self, p, path, r, top, bottom, line):
        self.draw(p, path, self.down(r, (0, top), (1, bottom)))
        self.light(p, path, line, 1.2, 0.8)

    def line_of(self, p, x, right, y):
        """A line of a quill from a ring to a rhombus."""
        a, b, m = x + 9, right - 9, (x + right) / 2
        self.draw(p, circle(x + 5, y, 2.6), None, "magi", 1.1)
        self.draw(p, polygon(((a, y - 0.3), (m, y - 0.9), (b, y - 0.2), (b, y + 0.2), (m, y + 0.8), (a, y + 0.3))), "magi")
        self.draw(p, polygon(((right - 4, y - 3.5), (right - 0.5, y), (right - 4, y + 3.5), (right - 7.5, y))), "magi")

    def locket(self, p, x, y, r):
        self.glow(p, x, y, r * 1.35, r * 1.35, "#ff9a2e", 0.7)
        self.draw(p, circle(x, y, r), "night")
        near = r * 0.74
        self.draw(p, circle(x, y, near), self.down(QRectF(x - r, y - r, 2 * r, 2 * r), (0, "#f8ebc6"), (1, "#cfae72")))
        return near

    def locket_rim(self, p, x, y, r):
        self.light(p, circle(x, y, r), w=1.4)
        self.draw(p, circle(x, y, r * 0.74), None, "mag", 1)
        for i in range(12):
            b = math.radians(i * 30)
            self.rune(p, x + r * 0.87 * math.cos(b), y + r * 0.87 * math.sin(b), 1.8, i + 60, "#ffdca0", 1, 0.8, i * 30 + 90)

    def mark_line(self, c):
        return self.q("inkc")

    def shape(self, r):
        return rounded(r, min(14.0, r.height() / 2) if r.width() > 30 else 6)

    def box(self, r):
        return rounded(r, min(9.0, r.height() / 3))

    def light(self, p, path, c="mag", w=1.2, a=1.0):
        for wide, share in ((7, 0.08), (4.5, 0.14), (2.6, 0.26)):
            self.draw(p, path, None, self.q(c, share * a), wide)
        self.draw(p, path, None, self.q(c), w)

    def body(self, r, over=False):
        if self.plate:
            return self.down(r, (0, "#83372a" if over else "#6a2a1c"), (1, "#4a1b15" if over else "#3a140f"))
        return self.down(r, (0, "#fffbe8" if over else "#fbf0cf"), (1, "#ecd29c" if over else "#dfc28a"))

    def lit(self, r):
        return self.down(r, (0, "#4b2410"), (0.5, "night"), (1, "#4b2410"))

    def solid(self, r, over=False):
        return self.down(r, (0, "#cf422d" if over else "#c23a27"), (0.5, "#a3241c"), (1, "#74130f"))

    def edge(self, p, path, r, st):
        """A small ring at each end."""
        if r.width() <= 30 or r.height() < 14:
            return
        m = r.center().y()
        if not (st.on or st.main or st.armed):
            self.draw(p, self.shape(r.adjusted(2, 2, -2, -2)), None, self.q("mag" if self.plate else "magi", 0.55), 0.7)
        for x in (r.left() + 2.2, r.right() - 2.2):
            self.draw(p, circle(x, m, 1.9), "#fff3d6" if st.on or st.main else "#f7e6ba", "#8a3d0a", 0.8)

    def shine(self, p, path, r):
        self.light(p, path, w=1.6)
        for x in (r.left() + 2.4, r.right() - 2.4) if r.width() > 30 else ():
            self.draw(p, circle(x, r.center().y(), 2), "#fff3d6", "#8a3d0a", 0.7)

    def knot(self, p, x, y):
        self.draw(p, polygon(((x, y - 2.8), (x + 3, y), (x, y + 2.8), (x - 3, y))), "red" if not self.plate else "mag")

    def hot(self, p, r, st):
        """What can be thrown: a dark cell with light in it (the words are light there: property "hot" of the style sheet)."""
        path = rounded(r, min(12.0, r.height() / 2.6))
        self.draw(p, path, self.down(r, (0, "#6d3520" if st.over else "#5a2a17"), (1, "#2a120b")))
        self.light(p, path, w=1.3)
        p.save()
        p.setClipPath(path)
        p.fillRect(QRectF(r.left(), r.bottom() - 2.4, r.width(), 3), self.q("mag"))
        p.restore()

    def plain(self, r):
        return self.down(r, (0, self.q("#5a2a1c", 0.55)), (1, self.q("#24120c", 0.6))) if self.plate else self.q("#f3e3b8", 0.86)

    def fluid(self, r, c, words):
        b = self.q(c)
        return b if words else self.down(r, (0, b.darker(120)), (0.4, b.lighter(118)), (1, b.darker(155)))

    def point(self, p, x, r, c):
        self.glow(p, x, r.center().y(), 15, r.height(), c, 0.9)
        self.draw(p, circle(x, r.center().y(), min(3.6, r.height() / 2.4)), "#fff6e0", c, 1.2)

    def rim(self, r):
        return self.q("mag" if self.plate else "inkc")

    def gemstone(self, p, x, y, r, free, reaction, st):
        """A planet with an orbit, or a violet crystal for a reaction; spent = dark."""
        if not free:
            return self.draw(p, circle(x, y, r * 0.92), self.q("#0f0807", 0.92), "#a5825f", 1, (2.2, 2.2))
        c = "#c79bff" if reaction else "mag"
        self.glow(p, x, y, r * 1.6, r * 1.6, c, 0.5)
        if reaction:
            path = polygon(self.ring(x, y, r + 0.6, 4)).united(polygon(self.ring(x, y, r + 0.6, 4, 45)))
            self.draw(p, path, "#50287e" if st.over else "#3f2063")
            return self.light(p, path, c, 1.3)
        self.draw(p, circle(x, y, r * 0.92), "#8d4119" if st.over else "#7a3512")
        self.light(p, circle(x, y, r * 0.92), c, 1.3)
        self.draw(p, circle(x, y, r * 0.68), "#5c260f", self.q("mag", 0.7), 0.7)
        return None

    def jewel_ink(self, free):
        return self.q("#fff6e2" if free else "#d8c3a0")

    def medal(self, p, x, y, r):
        self.glow(p, x, y, r * 1.9, r * 1.6, "#ff9a2e", 0.7)
        self.draw(p, circle(x, y, r), "night")
        self.light(p, circle(x, y, r), w=1.6)
        self.draw(p, circle(x, y, r * 0.86), None, self.q("mag", 0.55), 0.7)
        for turn in (-1, 1):
            self.rune(p, x + turn * r * 1.5, y, 5, 5 + turn, "red", 0.9, 1.4)

    # ------------------------------------------------------------ the blocks
    def torn(self, r):
        """The edge of a sheet: small teeth, here and there a deeper one."""
        rnd, pts = random.Random(SEED + int(r.width()) * 3 + int(r.height())), []

        def side(x0, y0, x1, y1, nx, ny):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / STEP))
            wave = [rnd.gauss(0.9, 0.8) for _ in range(n // 8 + 2)]
            deep = {rnd.randrange(n) for _ in range(max(1, n // 32))}
            for i in range(n):
                part = i / 8
                a = wave[int(part)] * (1 - part % 1) + wave[int(part) + 1] * (part % 1) + rnd.gauss(0, 0.4) + (2.0 if i in deep else 0)
                a = max(0.0, min(FAR, a))
                pts.append((x0 + (x1 - x0) * i / n + nx * a, y0 + (y1 - y0) * i / n + ny * a))
        side(r.left() + 2, r.top(), r.right() - 2, r.top(), 0, 1)
        side(r.right(), r.top() + 2, r.right(), r.bottom() - 2, -1, 0)
        side(r.right() - 2, r.bottom(), r.left() + 2, r.bottom(), 0, -1)
        side(r.left(), r.bottom() - 2, r.left(), r.top() + 2, 1, 0)
        return polygon(pts)

    def rune(self, p, x, y, size, seed, c, a, w=0.9, turn=0.0):
        """Own invented signs: a staff and two or three twigs."""
        rnd = random.Random(seed)
        p.save()
        p.translate(x, y)
        p.rotate(turn)
        path = QPainterPath()
        path.moveTo(0, -size)
        path.lineTo(0, size)
        for _ in range(2 + seed % 2):
            top, way = (rnd.randrange(4) / 3 * 2 - 1) * size, rnd.choice((-1, 1))
            path.moveTo(0, top)
            path.lineTo(way * size * 0.8, top + rnd.choice((-1, 1)) * size * 0.6)
        self.draw(p, path, None, self.q(c, a), w)
        p.restore()

    def spell(self, p, cx, cy, r, a, c="magi"):
        """The circle of a spell."""
        for k, w in ((1, 1.3), (0.96, 0.6), (0.80, 1), (0.42, 1), (0.38, 0.6)):
            self.draw(p, circle(cx, cy, r * k), None, self.q(c, a), w)
        for start in (22.5, 67.5):
            self.draw(p, polygon([(cx + r * 0.8 * math.cos(math.radians(start + i * 90)), cy + r * 0.8 * math.sin(math.radians(start + i * 90))) for i in range(4)]),
                      None, self.q(c, a * 0.8), 0.8)
        for i in range(24):
            b = math.radians(i * 15)
            self.rune(p, cx + r * 0.88 * math.cos(b), cy + r * 0.88 * math.sin(b), r * 0.055, 31 + i, c, min(1.0, a * 1.4), 1, i * 15 + 90)

    def desk(self, p, r):
        textures.tile(p, r, "parchment_desk_wood")
        self.glow(p, r.width() * 0.4, 120, r.width() * 0.55, 420, "#ffb765", 0.20)

    def paint_sheet(self, p, r, kind):
        if kind == "plate" or self.plate:
            return self.glass(p, r)
        path = self.torn(r)
        p.save()
        p.setClipPath(path)
        textures.tile(p, r, "parchment_paper")
        for wide, a in ((26, 0.07), (15, 0.10), (7, 0.18), (3, 0.32)):
            self.draw(p, path, None, self.q("#6b3a12", a), wide)
        self.glow(p, r.center().x(), r.center().y(), r.width() * 0.55, r.height() * 0.55, "#fff3c8", 0.35)
        if kind == "ac":
            p.setClipRect(r.adjusted(0, 28 * self.scale, 0, 0), Qt.IntersectClip)
            self.spell(p, r.left() + r.width() * 0.37, r.top() + r.height() * 0.57, min(118 * self.scale, r.width() * 0.38), 0.45)
        elif r.height() > 260:
            self.spell(p, r.center().x(), r.bottom() - 60, min(100, r.width() * 0.4), 0.22)
        elif r.width() > 500 and r.height() > 150:
            self.spell(p, r.right() - 66, r.bottom() - 46, 92, 0.32)
        p.restore()
        self.draw(p, path, None, self.q("#ff9a2e", 0.30), 2.4)               # light from under the sheet
        self.draw(p, path, None, self.q("#4a270d", 0.8), 0.7)
        inner = rounded(r.adjusted(4, 4, -4, -4), 8)
        self.draw(p, inner, None, self.q("magi", 0.8), 1)
        for y in (r.top() + 4, r.bottom() - 4):
            self.draw(p, circle(r.center().x(), y, 2.6), "#f3e2b6", "magi", 1)

    def glass(self, p, r):
        q = r.adjusted(1.4, 1.4, -1.4, -1.4)
        path = rounded(q, q.height() / 2 if q.height() < 40 else 11)
        share = self.q("background_overlay").alphaF()
        self.draw(p, path, self.across(q, (0, self.q("#24120c", share)), (0.5, self.q("#170d10", share)), (1, self.q("#24120c", share))))
        p.save()
        p.setClipPath(path)
        for x in (q.left() + 10, q.right() - 10):
            self.spell(p, x, q.center().y(), 62, 0.13, "mag")
        p.restore()
        self.draw(p, path, None, self.q("#1a0b05", 0.7), 3)
        self.light(p, path, "overlay_frame", 1.2, 0.8)
