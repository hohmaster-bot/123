""""Dark gold" (package 97): blocks with a gold line, concave corners and a gem in each; buttons are cut stones; an astrolabe behind the AC."""
import math

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainterPath

from wp.ui.skins import textures
from wp.ui.skins.base import Skin, circle, polygon
from wp.ui.skins.signs import Signs

R = 5                                  # px: the concave corner
SAPPHIRE = "#4fa0ff"


class Gold(Signs, Skin):
    TITLE = "Philosopher"
    COLORS = {"bg0": "#0c1420", "bg1": "#05080e", "sf0": "#182742", "sf1": "#0c1627", "cell0": "#070d18", "cell1": "#0e1a2e", "dim": "#927540",
              "b0": "#2a4063", "b1": "#172741", "on0": "#80602a", "on1": "#46330f", "wheel0": "#0b1424", "wheel1": "#1a2c4b"}

    def shape(self, r):
        k = min(9.0, r.height() * 0.34, r.width() * 0.3)
        m = r.center().y()
        return polygon(((r.left() + k, r.top()), (r.right() - k, r.top()), (r.right(), m), (r.right() - k, r.bottom()), (r.left() + k, r.bottom()), (r.left(), m)))

    def notch(self, r, c=R):
        x, y, w, h = r.x(), r.y(), r.width(), r.height()
        c = min(c, w / 4, h / 4)
        path = QPainterPath()
        path.moveTo(x + c, y)
        path.lineTo(x + w - c, y)
        path.arcTo(QRectF(x + w - c, y - c, 2 * c, 2 * c), 180, 90)
        path.lineTo(x + w, y + h - c)
        path.arcTo(QRectF(x + w - c, y + h - c, 2 * c, 2 * c), 90, 90)
        path.lineTo(x + c, y + h)
        path.arcTo(QRectF(x - c, y + h - c, 2 * c, 2 * c), 0, 90)
        path.lineTo(x, y + c)
        path.arcTo(QRectF(x - c, y - c, 2 * c, 2 * c), 270, 90)
        path.closeSubpath()
        return path

    def box(self, r):
        return self.notch(r, 6)

    def body(self, r, over=False):
        return self.down(r, (0, "#3a5583" if over else "b0"), (1, "#22385c" if over else "b1"))

    def lit(self, r):
        return self.down(r, (0, "on0"), (1, "on1"))

    def solid(self, r, over=False):
        return self.down(r, (0, "#fff6d8" if over else "#fbeec2"), (0.48, "#dcb869"), (0.52, "#cfa655"), (1, "#b58a3c"))

    def rim(self, r):
        return self.down(r, (0, "frame"), (1, "dim"))

    def edge(self, p, path, r, st):
        """The facets of the stone at both ends."""
        if r.width() < 24 or st.armed:
            return
        k, m = min(9.0, r.height() * 0.34), r.center().y()
        for x, turn in ((r.left(), 1), (r.right(), -1)):
            self.draw(p, polygon(((x + turn * 0.8, m), (x + turn * k, r.top() + 0.6), (x + turn * k * 1.5, m))), self.q("#ffffff", 0.35 if st.main else 0.18))
            self.draw(p, polygon(((x + turn * 0.8, m), (x + turn * k, r.bottom() - 0.6), (x + turn * k * 1.5, m))), self.q("#000000", 0.22))
        p.fillRect(QRectF(r.left() + k + 1, r.top() + 0.8, r.width() - 2 * k - 2, 1), self.q("#ffffff", 0.22))

    def shine(self, p, path, r):
        super().shine(p, path, r)
        if r.width() > 30:
            for x in (r.left() + 2.6, r.right() - 2.6):
                self.gem(p, x, r.center().y(), 2.6)

    def knot(self, p, x, y):
        self.gem(p, x, y, 2.8)

    def corners(self, p, r, st):
        for x in (r.left() + 2, r.right() - 2):
            for y in (r.top() + 2, r.bottom() - 2):
                self.gem(p, x, y, 2.2 if st.on else 1.6, "frame")

    def groove(self, r):
        k, m = min(r.height() * 0.45, r.width() * 0.3), r.center().y()
        return polygon(((r.left() + k, r.top()), (r.right() - k, r.top()), (r.right(), m), (r.right() - k, r.bottom()), (r.left() + k, r.bottom()), (r.left(), m)))

    def point(self, p, x, r, c):
        m, k = r.center().y(), 3.2
        self.glow(p, x, m, 12, r.height(), c, 0.6)
        self.draw(p, polygon(((x, r.top() - 0.4), (x + k, m), (x, r.bottom() + 0.4), (x - k, m))), "#fff3cc", "#3a2a0c", 0.6)

    def gemstone(self, p, x, y, r, free, reaction, st):
        """A cut octagon, or a violet diamond for a reaction; spent = an empty setting."""
        n, turn = (4, 0) if reaction else (8, 22.5)
        far, near = self.ring(x, y, r + (1 if reaction else 0), n, turn), self.ring(x, y, r * (0.8 if reaction else 0.71), n, turn)
        if not free:
            self.draw(p, polygon(far), "tube_empty", "control_outline", 1.1)
            return self.draw(p, polygon(near), None, self.q("dim", 0.6), 0.7)
        base = self.q("#8a3fd0" if reaction else "#2f74d0")
        base = base.lighter(118) if st.over else base
        self.glow(p, x, y, r * 1.6, r * 1.6, base, 0.5)
        for i in range(n):
            up = -math.sin(math.radians(turn + (i + 0.5) * 360 / n))
            self.draw(p, polygon((far[i], far[(i + 1) % n], near[(i + 1) % n], near[i])), base.lighter(int(100 + 60 * up)) if up >= 0 else base.darker(int(100 - 70 * up)))
        self.draw(p, polygon(near), base.darker(135), self.q("#ffffff", 0.5), 0.7)
        self.draw(p, polygon(far), None, "frame_hi", 1.3)

    def medal(self, p, x, y, r):
        self.glow(p, x, y, r * 1.9, r * 1.6, "#e9b95a", 0.40)
        box = QRectF(x - r, y - r, 2 * r, 2 * r)
        self.draw(p, circle(x, y, r), self.down(box, (0, "#20355a"), (1, "#070d18")), self.down(box, (0, "frame_hi"), (1, "dim")), 1.8)
        self.draw(p, circle(x, y, r * 0.86), None, self.q("frame", 0.6), 0.7)
        for turn in (-1, 1):
            self.gem(p, x + turn * r, y, 2.6)

    # ------------------------------------------------------------ the blocks
    def dial(self, p, cx, cy, r, a):
        """An astrolabe engraved in the plate."""
        for k, w in ((1, 1.4), (0.93, 0.7), (0.72, 1), (0.40, 1)):
            self.draw(p, circle(cx, cy, r * k), None, self.q("frame", a), w)
        for i in range(48):
            b, near = math.radians(i * 7.5), 0.86 if i % 4 == 0 else 0.895
            self.draw(p, polygon(((cx + r * near * math.cos(b), cy + r * near * math.sin(b)), (cx + r * 0.93 * math.cos(b), cy + r * 0.93 * math.sin(b))), False),
                      None, self.q("frame", a), 1.1)
        for i in range(8):
            b, far = math.radians(i * 45), r * (0.72 if i % 2 == 0 else 0.56)
            c = b + math.pi / 2
            self.draw(p, polygon(((cx + far * math.cos(b), cy + far * math.sin(b)), (cx + r * 0.07 * math.cos(c), cy + r * 0.07 * math.sin(c)),
                                  (cx - r * 0.07 * math.cos(c), cy - r * 0.07 * math.sin(c)))), self.q("frame", a * 0.45), self.q("frame", a), 0.7)

    def desk(self, p, r):
        p.fillRect(r, self.down(QRectF(0, 0, r.width(), max(r.height(), 698)), (0, "bg0"), (1, "bg1")))
        self.glow(p, r.width() / 2, 0, r.width() * 0.55, 330, "#2f4f86", 0.38)
        textures.tile(p, r, "gold_weave")

    def paint_sheet(self, p, r, kind):
        if kind == "plate" or self.plate:
            return self.glass(p, r, kind)
        q = r.adjusted(1, 1, -1, -1)
        path = self.notch(q)
        self.draw(p, path, self.down(q, (0, "sf0"), (min(0.5, 70 / max(1, q.height())), "#122039"), (1, "sf1")))
        p.save()
        p.setClipPath(path)
        self.glow(p, q.center().x(), q.top(), q.width() * 0.6, min(q.height(), 90), "#5b84c4", 0.20)
        p.setOpacity(0.5)
        textures.tile(p, q, "gold_weave")
        p.setOpacity(1)
        self.dials(p, q, kind)
        p.restore()
        self.draw(p, path, None, self.down(q, (0, "frame"), (0.5, "dim"), (1, "#6f5930")), 1)
        self.draw(p, self.notch(q.adjusted(3, 3, -3, -3), 4), None, self.q("frame", 0.17), 1)
        far = min(30, q.height() * 0.4)
        for sx, ex in ((q.left(), 1), (q.right(), -1)):
            for sy, ey in ((q.top(), 1), (q.bottom(), -1)):
                a, b = sx + ex * R, sx + ex * (R + far)
                line = QRectF(min(a, b), sy - 0.8, far, 1.6)
                p.fillRect(line, self.across(line, (0 if ex > 0 else 1, "frame_hi"), (1 if ex > 0 else 0, self.q("frame_hi", 0))))
                a, b = sy + ey * R, sy + ey * (R + far)
                line = QRectF(sx - 0.8, min(a, b), 1.6, far)
                p.fillRect(line, self.down(line, (0 if ey > 0 else 1, "frame_hi"), (1 if ey > 0 else 0, self.q("frame_hi", 0))))
                self.gem(p, sx + ex * 2.2, sy + ey * 2.2, 2.8)

    def dials(self, p, r, kind):
        if kind == "ac":
            p.setClipRect(r.adjusted(0, 27 * self.scale, 0, 0), Qt.IntersectClip)
            self.dial(p, r.left() + r.width() * 0.37, r.top() + r.height() * 0.57, min(126 * self.scale, r.width() * 0.4), 0.45)
        elif r.height() > 260:
            self.dial(p, r.center().x(), r.bottom() - 70, min(104, r.width() * 0.4), 0.16)
        elif r.width() > 500 and r.height() > 150:
            self.dial(p, r.right() - 60, r.bottom() - 40, 96, 0.24)

    def glass(self, p, r, kind):
        """A plate of Lite: dark glass that narrows to a jewel at the side of the middle of the screen."""
        q = r.adjusted(1, 1, -1, -1)
        path = self.shape(q) if q.height() < 40 else self.notch(q)
        share = self.q("background_overlay").alphaF()
        self.draw(p, path, self.across(q, (0, self.q("#142744", share)), (0.5, self.q("#0a1220", share)), (1, self.q("#142744", share))))
        self.draw(p, path, None, self.q("#000000", 0.5), 3.4)
        self.draw(p, path, None, self.across(q, (0, "overlay_frame"), (0.35, "frame"), (0.75, "overlay_frame_2"), (1, "overlay_frame")), 1.4)
        for x in (q.left() + 3.6, q.right() - 3.6) if q.height() < 40 else ():
            m = q.center().y()
            self.draw(p, polygon(((x, m - 3.6), (x + 3.6, m), (x, m + 3.6), (x - 3.6, m))), SAPPHIRE, "overlay_frame", 0.9)
