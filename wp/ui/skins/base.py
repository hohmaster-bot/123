"""What every skin has in common: the drawing kit and the parts of the window made of a few shapes and colours that the class of a skin gives
(package 97; drawings: Wp_claude/UI/skins/src). The six kinds of what can be pressed stay apart by SHAPE in every skin (ux5): act = a thick
lower edge, pick = a tile in a sunken strip, tab = no frame, a line below, lamp = a round lamp, count = a number between arrows, open = flat."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient

SHEETS = 160                           # kept backgrounds of blocks
GLOW = ((0, 1), (0.35, 0.6), (0.7, 0.16), (1, 0))
HATCH = 5                              # px between the lines over what cannot be pressed
KEY = 2.5                              # px: the thick lower edge of a key


def tint(text, a=1.0):
    """A colour of a token or of a drawing, `a` times as strong."""
    if isinstance(text, QColor):
        c = QColor(text)
    elif str(text).startswith("rgba"):
        c = QColor(*(int(x) for x in text[text.index("(") + 1:-1].split(",")))
    else:
        c = QColor(str(text))
    c.setAlphaF(max(0.0, min(1.0, c.alphaF() * a)))
    return c


def polygon(points, close=True):
    path = QPainterPath()
    path.addPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    if close:
        path.closeSubpath()
    return path


def circle(x, y, r):
    path = QPainterPath()
    path.addEllipse(QPointF(x, y), r, r)
    return path


def rounded(r, radius):
    path = QPainterPath()
    path.addRoundedRect(r, radius, radius)
    return path


class Skin:
    COLORS = {}                        # the shades of the drawing that are no token
    TITLE = ""                         # the family of the titles

    def __init__(self):
        self.toks, self.scale, self.kept, self.sign_of = {}, 1.0, {}, None

    def dress(self, tokens, scale):
        if tokens != self.toks or scale != self.scale:
            self.kept.clear()
        self.toks, self.scale = dict(tokens), float(scale)
        self.plate = bool(tokens.get("overlay_on"))              # Lite and the wheels: glass over the game

    # ------------------------------------------------------------ the kit
    def q(self, name, a=1.0):
        return tint(name if isinstance(name, QColor) else self.COLORS.get(name) or self.toks.get(name) or name, a)

    def down(self, r, *stops):
        g = QLinearGradient(0, r.top(), 0, r.bottom())
        for at, c in stops:
            g.setColorAt(at, c if isinstance(c, QColor) else self.q(c))
        return g

    def across(self, r, *stops):
        g = QLinearGradient(r.left(), 0, r.right(), 0)
        for at, c in stops:
            g.setColorAt(at, c if isinstance(c, QColor) else self.q(c))
        return g

    def draw(self, p, path, fill=None, pen=None, w=1.0, dash=None):
        p.setBrush(Qt.NoBrush if fill is None else QBrush(self.q(fill) if isinstance(fill, str) else fill))
        if pen is None:
            p.setPen(Qt.NoPen)
        else:
            z = QPen(QBrush(self.q(pen) if isinstance(pen, str) else pen), w)
            z.setJoinStyle(Qt.MiterJoin)
            z.setCapStyle(Qt.FlatCap)
            if dash:
                z.setDashPattern(dash)
            p.setPen(z)
        p.drawPath(path)

    def glow(self, p, x, y, rx, ry, c, a):
        """Light without a blur: one round gradient."""
        p.save()
        p.translate(x, y)
        p.scale(max(1.0, rx), max(1.0, ry))
        g = QRadialGradient(0, 0, 1)
        for at, k in GLOW:
            g.setColorAt(at, self.q(c, a * k))
        p.fillRect(QRectF(-1, -1, 2, 2), g)
        p.restore()

    def gem(self, p, x, y, r, c="frame_hi"):
        self.draw(p, polygon(((x, y - r), (x + r, y), (x, y + r), (x - r, y))), c, "#3a2a0c", 0.6)
        self.draw(p, polygon(((x, y - r * 0.8), (x + r * 0.8, y), (x, y))), self.q("#ffffff", 0.45))
        self.draw(p, polygon(((x, y + r * 0.8), (x - r * 0.8, y), (x, y))), self.q("#000000", 0.28))

    # ------------------------------------------------------------ what a skin says of itself
    def shape(self, r):
        """The outline of a button."""
        return rounded(r, self.scale * 4)

    def box(self, r):
        """The outline of a plain number."""
        return rounded(r, self.scale * 4)

    def body(self, r, over=False):
        """The filling of a usual button."""
        return self.q("button_secondary")

    def lit(self, r):
        """The filling of what is chosen or switched on."""
        return self.q("on_fill")

    def solid(self, r, over=False):
        """The filling of the main button."""
        return self.q("accent")

    def rim(self, r):
        """The line round a button."""
        return self.q("control_outline")

    def edge(self, p, path, r, st):
        """What a skin adds to a button (facets, rings)."""

    def shine(self, p, path, r):
        """The bright line round what is on."""
        self.draw(p, path, None, "on_line", 1.6)

    def paint_sheet(self, p, r, kind):
        """A block: r = its rectangle at 0, 0."""

    def desk(self, p, r):
        """The window behind the blocks."""
        p.fillRect(r, self.q("desk"))

    # ------------------------------------------------------------ blocks
    def sheet(self, p, rect, kind, ratio):
        """The background of a block, painted once for a size (package 97, stage 5.2)."""
        key = (kind, rect.width(), rect.height(), ratio, self.plate)
        got = self.kept.get(key)
        if got is None:
            if len(self.kept) >= SHEETS:
                self.kept.clear()
            got = QPixmap(max(1, int(math.ceil(rect.width() * ratio))), max(1, int(math.ceil(rect.height() * ratio))))
            got.setDevicePixelRatio(ratio)
            got.fill(Qt.transparent)
            q = QPainter(got)
            q.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
            self.paint_sheet(q, QRectF(0, 0, rect.width(), rect.height()), kind)
            q.end()
            self.kept[key] = got
        p.drawPixmap(rect.topLeft(), got)

    # ------------------------------------------------------------ the six kinds
    def button(self, p, rect, look, st, flat=False):
        """look = the kind (ns_look.LOOKS); flat = no key edge (an arrow, a square); the words are drawn by the widget."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(0.8, 0.8, -0.8, -0.8)
        if look == "tab":
            self.tab(p, r, st)
        elif look == "pick":
            self.tile(p, r, st)
        elif st.off or st.dash:
            self.empty(p, r, st)
        else:
            self.full(p, r, st, look == "act" and not flat)
        if st.focus:
            self.draw(p, self.shape(r.adjusted(0.3, 0.3, -0.3, -0.3)) if look != "tab" else rounded(r, 2), None, "focus_ring", 2)
        p.restore()

    def full(self, p, r, st, key):
        edge = min(KEY * self.scale, r.height() / 6) if key else 0
        face = r.adjusted(0, edge if st.down else 0, 0, 0 if st.down else -edge)
        if key and not st.down:
            self.draw(p, self.shape(r), "key_edge_main" if st.main else "confirm_fill" if st.armed else "key_edge")
        path = self.shape(face)
        fill = (self.q("confirm_fill") if st.armed else self.solid(face, st.over) if st.main else self.lit(face) if st.on else self.body(face, st.over))
        self.draw(p, path, fill, None if st.on else self.q("text") if st.over and not st.main else self.rim(face), 2 if st.over else 1.1)
        self.edge(p, path, face, st)
        if st.on:
            self.shine(p, path, face)
        if st.danger and not st.armed:               # dangerous = a double frame
            self.draw(p, path, None, "button_danger_text", 1.2)
            self.draw(p, self.shape(face.adjusted(2.6, 2.6, -2.6, -2.6)), None, "button_danger_text", 1)
        elif st.armed:
            self.draw(p, path, None, "confirm_text", 1.2)

    def empty(self, p, r, st):
        """Cannot be pressed: flat and hatched; "add something": a dashed outline."""
        path = self.shape(r)
        if st.off:
            self.draw(p, path, self.q("disabled_fill", 0.8))
            p.save()
            p.setClipPath(path)
            p.setPen(QPen(self.q("disabled_text", 0.22), 1))
            x = r.left() - r.height()
            while x < r.right():
                p.drawLine(QPointF(x, r.bottom()), QPointF(x + r.height(), r.top()))
                x += HATCH
            p.restore()
        elif st.over:
            self.draw(p, path, self.q("button_secondary", 0.7))
        self.draw(p, path, None, "disabled_text" if st.off else "control_outline", 1.1, (4, 3))

    def strip(self, p, rect):
        """The sunken strip of "one of several"."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(0.6, 0.6, -0.6, -0.6)
        self.draw(p, self.shape(r), "trough", "control_outline", 1)
        p.restore()

    def tile(self, p, r, st):
        if st.on:
            self.draw(p, self.shape(r), self.lit(r))
            self.draw(p, self.shape(r), None, "on_line", 2)
        elif st.over:
            self.draw(p, self.shape(r), self.q("button_secondary", 0.75))
        if st.off:
            self.draw(p, self.shape(r), None, "disabled_text", 1, (3, 3))

    def tab(self, p, r, st):
        """No frame: a line below, thick under the chosen one."""
        if st.over:
            p.fillRect(r, self.q("button_secondary", 0.6))
        if st.on:
            self.glow(p, r.center().x(), r.bottom(), r.width() * 0.6, r.height() * 0.7, "on_line", 0.30)
            p.fillRect(QRectF(r.left(), r.bottom() - 2.4, r.width(), 3), self.q("on_line" if self.plate else "accent"))
            self.knot(p, r.center().x(), r.bottom() - 1.4)
        else:
            p.fillRect(QRectF(r.left(), r.bottom() - 0.4, r.width(), 1), self.q("control_outline"))

    def knot(self, p, x, y):
        """The small sign in the middle of a line."""

    def counter(self, p, rect, on, idle, over):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(0.8, 0.8, -0.8, -0.8)
        path = self.box(r)
        self.draw(p, path, self.lit(r) if on else None if idle else self.body(r, over), "on_line" if on else "control_outline", 1.4 if on else 1,
                  (4, 3) if idle else None)
        p.restore()

    def cell(self, p, rect, st, throws):
        """A word over a number: throws = it can be pressed to throw (the shape of a button), else a plain cell."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(0.8, 0.8, -0.8, -0.8)
        if throws:
            self.hot(p, r, st)
        else:
            path = self.box(r)
            self.draw(p, path, self.lit(r) if st.on else self.plain(r), "on_line" if st.on else "text" if st.over else "control_outline", 1.5 if st.on else 1)
            self.corners(p, r, st)
        if st.focus:
            self.draw(p, self.box(r), None, "focus_ring", 2)
        p.restore()

    def hot(self, p, r, st):
        self.full(p, r, st, True)

    def plain(self, r):
        return self.down(r, (0, "cell0"), (1, "cell1"))

    def corners(self, p, r, st):
        """What a skin adds to a plain cell."""

    def rank(self, p, rect, name, advanced):
        """A trained skill: advanced = a bright frame with two corner brackets at the top; specialised = a thick one, its lower edge thicker."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(1, 1, -1, -1)
        line = "skill_adv_line" if advanced else "skill_spec_line"
        path = self.shape(r)
        self.draw(p, path, self.across(r, (0, self.q(line, 0.16)), (0.6, self.q(line, 0))), line, 1.3 if advanced else 2.2)
        p.setClipPath(path)
        p.fillRect(QRectF(r.left(), r.bottom() - (2.4 if advanced else 4), r.width(), 5), self.q(line))
        if advanced:
            p.setClipping(False)
            side, mark = 7 * self.scale, self.q("skill_adv_mark")
            for x in (r.left(), r.right() - side):
                p.fillRect(QRectF(x, r.top() - 0.5, side, 2), mark)
            for x in (r.left() - 0.5, r.right() - 1.5):
                p.fillRect(QRectF(x, r.top() - 0.5, 2, side), mark)
        p.restore()

    # the actions, and the middle of the AC
    def jewel_ink(self, free):
        return self.q("#ffffff" if free else "disabled_text")

    def jewel(self, p, rect, free, reaction, st):
        """An action or a reaction: free or spent; the number is drawn by the widget."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect)
        self.gemstone(p, r.center().x(), r.center().y(), min(r.width(), r.height()) / 2 - 1.2, free, reaction, st)
        if st.focus:
            self.draw(p, rounded(r.adjusted(1, 1, -1, -1), 3), None, "focus_ring", 2)
        p.restore()

    def gemstone(self, p, x, y, r, free, reaction, st):
        self.draw(p, circle(x, y, r), "reaction_square" if reaction else "action_square")

    def ring(self, x, y, r, n, turn=0.0):
        """n points round a middle."""
        return [(x + r * math.cos(math.radians(turn + i * 360 / n)), y + r * math.sin(math.radians(turn + i * 360 / n))) for i in range(n)]

    def you(self, p, rect):
        """The middle cell of the AC ("You")."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect)
        x, y, side = r.center().x(), r.center().y(), r.height() / 2 - 1.5
        self.medal(p, x, y, side)
        self.pointer(p, x, y, side)
        p.restore()

    def medal(self, p, x, y, r):
        self.draw(p, circle(x, y, r), "tube_empty", "frame", 1.5)

    def bare(self, p, rect, st):
        """Words without a frame: only the mouse over them and the focus are seen."""
        r = QRectF(rect).adjusted(0.8, 0.8, -0.8, -0.8)
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        if st.on:
            self.draw(p, self.box(r), self.lit(r), "on_line", 1.3)
        elif st.over or st.down:
            self.draw(p, self.box(r), self.q("button_secondary", 0.75))
        if st.focus:
            self.draw(p, self.box(r), None, "focus_ring", 2)
        p.restore()

    def editing(self, p, rect):
        """The frame of a block in the layout editor."""
        r = QRectF(rect).adjusted(1, 1, -1, -1)
        self.draw(p, rounded(r, 2), None, "block_border_edit", 2, (4, 3))
        for x in (r.left(), r.right() - 6):
            for y in (r.top(), r.bottom() - 6):
                p.fillRect(QRectF(x, y, 6, 6), self.q("block_border_edit"))

    # ------------------------------------------------------------ bars
    def groove(self, r):
        """The outline of a bar."""
        return rounded(r, r.height() / 2)

    def fluid(self, r, c, words):
        b = self.q(c)
        return b if words else self.down(r, (0, b.lighter(125)), (0.45, b), (1, b.darker(150)))

    def point(self, p, x, r, c):
        """The bright mark at the value."""

    def bar(self, p, rect, share, token, ticks=(), words=False, extra=0.0, extra_ticks=()):
        """ticks = places 0 .. 1 of the divisions; words = something is written on it: calm, no mark; extra = the temporary HP."""
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(0.6, 0.6, -0.6, -0.6)
        path = self.groove(r)
        self.draw(p, path, "field_fill" if words else "tube_empty")
        p.setClipPath(path)
        x = r.left() + r.width() * max(0.0, min(1.0, share))
        if share > 0:
            p.fillRect(QRectF(r.left(), r.top(), x - r.left(), r.height()), self.fluid(r, token, words))
        if extra > 0:
            low = QRectF(r.left(), r.bottom() - r.height() / 3, r.width() * extra, r.height() / 3)
            p.fillRect(low, self.q("temp_hp"))
            for at in extra_ticks:
                if at <= extra:
                    p.fillRect(QRectF(r.left() + r.width() * at, low.top(), 1, low.height()), self.q("#000000", 0.7))
        for at in ticks:
            here = r.left() + r.width() * at
            p.fillRect(QRectF(here - 0.5, r.top(), 1.2, r.height()), self.q("tube_segment") if here < x else self.q("control_outline"))
        p.setClipping(False)
        self.draw(p, path, None, self.rim(r), 1.1)
        if share > 0 and not words:
            self.point(p, min(r.right() - 2, x), r, token)
        p.restore()

    # ------------------------------------------------------------ the wheels
    def slice(self, p, path, lit, dim, strong, alpha):
        """A part of a wheel. alpha = 0 .. 255, how much of the game is covered."""
        r = path.boundingRect()
        a = alpha / 255.0
        g = QRadialGradient(r.center(), max(r.width(), r.height()) * 0.8)
        for at, c in ((0, "wheel1"), (1, "wheel0")):
            g.setColorAt(at, self.q(c, a))
        self.draw(p, path, self.q("on_fill", max(a, 0.92)) if lit else g)
        self.draw(p, path, None, self.q("#000000", 0.55), 3.4)
        self.draw(p, path, None, "on_line" if lit or strong else "overlay_frame_2" if dim else "overlay_frame", 2 if lit else 1.4, (4, 3) if dim else None)
