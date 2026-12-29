"""What a radial menu shows (package 79 C; split off radial_window.py in package 83): the sectors, the grey middle, the
page dots, the plate beside the wheel. A part of RadialMenu."""
import re

from PySide6.QtCore import QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPainterPath, QPen, QPixmap

from wp.app import number_cards as nc
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import radial as geo
from wp.app import small_card as sc
from wp.ui import card_paint
from wp.ui import icons as ui_icons
from wp.ui import radial_ring as ring_ui
from wp.ui import skins
from wp.ui import slot_icons as si
from wp.ui import stamp

NL = "\n"
PIC = 32                               # px at 100 %: the picture of a sector
SIDE_W = 300                           # px at 100 %: the plate with the details beside the wheel
SIDE_MIN = 210                         # px at 100 %: it is narrower beside the outer ring, never more than that
HALF_AIR = 0.75                        # a sector that is not lit has this much of the overlay opacity: half-transparent
LINE, CROSS = 2, 9                     # px: the lines of the wheel, half the cross of the middle
PAD, DOT, SEEN = 6, 7, 1               # the air inside a plate, a page dot, the alpha of the screen round the wheel
QUARTER = 90.0
ROOM = 100000                          # px: "as high as the text is"
TEXT_MAX = 600                         # letters of a description in the middle


def letters(name):
    """The first letters of the first two words."""
    return "".join(w[0] for w in re.findall(r"\w+", str(name))[:2]).upper()


class Shown:
    # ------------------------------------------------------------ what is shown
    def plate(self, i):
        """The place of the content of the sector i (of this window)."""
        w, h = self.ring.content
        x, y = self.ring.centres[i]
        return QRectF(self.centre.x() + x - w / 2, self.centre.y() + y - h / 2, w, h)

    def _circle(self, radius):
        return QRectF(self.centre.x() - radius, self.centre.y() - radius, 2 * radius, 2 * radius)

    def sector(self, i):
        """The slice of the wheel of the item i."""
        path = QPainterPath()
        outer, inner = self._circle(self.ring.outer), self._circle(self.ring.inner)
        if self.ring.count == 1:       # the whole ring
            path.addEllipse(outer)
            path.addEllipse(inner)
            return path
        step = self.ring.step
        start = QUARTER - (i * step - step / 2)          # Qt counts from "right", against the clock
        path.arcMoveTo(outer, start)
        path.arcTo(outer, start, -step)
        path.arcTo(inner, start - step, step)
        path.closeSubpath()
        return path

    def detail(self):
        """(title, text) of the plate beside the wheel: the lit item in full; None while nothing is lit."""
        tr, i = self.win.tr, self.lit_index
        if i is None and self.on_again:
            cell, way = self.again
            return tr("strike.wheel.again", name=", ".join(x for x in (cell["name"], way.name if way else "") if x)), ""
        if i is None:
            return None
        if self.lit_way is not None:
            way = self.way(i, self.lit_way)
            why = [way.why] if way.why else []
            title = way.name if self.circles[self.page][i]["kind"] == qc.ATTACK else "%s: %s" % (self.states[i].name, way.name)
            return title, NL.join(why + [way.text[:TEXT_MAX]] + ring_ui.page_line(self, i))
        cell, st = self.circles[self.page][i], self.states[i]
        if cell["kind"] == qc.ATTACK:
            r = next((r for r in qm.attacks(self.win.session) if r["id"] == cell["id"]), None)
            if r is not None:            # package 84: the inner sector IS the ordinary attack, and says so
                return "%s: %s" % (tr("attack.ordinary"), st.name), sc.plain(self.number_card())
        lines = [tr("quick.kind." + cell["kind"]) if not st.unknown else "", self.lives[i], st.why if st.why != self.lives[i] else "",
                 st.text[:TEXT_MAX]]
        return st.name, NL.join(x for x in lines if x)

    def number_card(self):
        """The card of the numbers in the plate (package 93 3.5) of an ordinary attack; None = the plate has words."""
        i = self.lit_index
        if i is None or self.lit_way is not None or self.circles[self.page][i]["kind"] != qc.ATTACK:
            return None
        row = next((r for r in qm.attacks(self.win.session) if r["id"] == self.circles[self.page][i]["id"]), None)
        return None if row is None else nc.whole(self.win.tr, self.win.session, row)

    def side(self):
        """Where the plate with the details stands (beside the wheel, on the screen); None while there is none."""
        got = self.detail()
        if got is None:
            return None
        width = int(SIDE_W * self.scale)
        if self.ringed:                # as wide as the room beside the outer ring, when that is enough to read
            x = self.centre.x()
            room = int(max(self.area.width() - x, x) - self.far() - geo.PLATE_GAP)
            width = max(int(SIDE_MIN * self.scale), min(width, room))
        head = QFontMetrics(self._font("label", True)).height()
        card = self.number_card()
        body = card_paint.height(self, card, width - 2 * PAD) if card is not None else QFontMetrics(
            self._font("caption")).boundingRect(QRect(0, 0, width - 2 * PAD, ROOM), Qt.TextWordWrap, got[1]).height()
        height = min(self.area.height(), head + body + 3 * PAD)
        x, y = geo.beside((self.centre.x(), self.centre.y()), self.ring, (width, height),
                          (0, 0, self.area.width(), self.area.height()), self.far())
        if self.ringed and abs(x + width / 2 - self.centre.x()) < self.far() + width / 2:
            x = self._away(width)      # no room beside (package 83): the edge away from what is lit
        return QRectF(x, y, width, height)

    def _away(self, width):
        """x of a plate that must lie over the wheel: at the edge of the screen on the other side of the lit item."""
        i = self.lit_index
        if self.lit_way is not None:
            dx = geo.cell_centre(self.ring, self.cells_of(i)[self.lit_way])[0]
        else:
            dx = self.ring.centres[i][0]
        return 0 if dx > 0 else self.area.width() - width

    def wedge(self, p, path, lit=False, dim=False, strong=False, token="surface", air=1.0):
        """A part of a wheel: in the look of the skin, else the colour `token` (lit = the accent) with a line, dashed = it cannot be pressed."""
        if skins.now() is not None:
            return skins.now().slice(p, path, lit, dim, strong, self.alpha)
        p.setBrush(self._color("accent", self.alpha) if lit else self._color(token, int(self.alpha * air)))
        p.setPen(QPen(self._color("accent" if strong else "control_outline"), LINE, Qt.DashLine if dim else Qt.SolidLine))
        return p.drawPath(path)

    def cross_ink(self):
        """The cross of the middle: dark on the grey of the plain styles, light on the glass of a skin."""
        return self._color("background" if skins.now() is None else "text")

    def disc_path(self, r):
        path = QPainterPath()
        path.addEllipse(self._circle(r))
        return path

    def _color(self, token, alpha=None):
        c = QColor(self.colors.get(token, "#808080"))
        if alpha is not None:
            c.setAlpha(alpha)
        return c

    def _font(self, size, bold=False):
        f = QFont(self.colors.get("font_family", ""))
        f.setPixelSize(int(float(self.colors.get("font_" + size, 13))))
        f.setBold(bold)
        return f

    def _picture(self, p, box, st, ink):
        self._face(p, box, st, ink)
        if getattr(st, "stamp", ()):     # package 84: the brand of the thing, lower right
            stamp.draw(p, stamp.corner_box(box), st.stamp, self.colors)

    def _face(self, p, box, st, ink):
        side = int(box.width())
        if st.picture:
            pm = QPixmap(st.picture)
            if not pm.isNull():
                pm = pm.scaled(box.size().toSize(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                return p.drawPixmap(box.topLeft().toPoint(), pm)
        if st.icon:
            return p.drawPixmap(box.topLeft().toPoint(), si.path_pixmap(st.icon, ink.name(), side))
        if st.mark:
            return p.drawPixmap(box.topLeft().toPoint(), ui_icons.pixmap(st.mark, self.colors, side, ink.name()))
        if st.slot:
            return p.drawPixmap(box.topLeft().toPoint(), si.pixmap(st.slot, ink.name(), side))
        p.setPen(QPen(ink, 1))           # no picture: one or two letters in a circle (DESIGN_SYSTEM 10.6)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(box.adjusted(1, 1, -1, -1))
        p.setFont(self._font("body", True))
        return p.drawText(box, Qt.AlignCenter, letters(st.name))

    def _text(self, p, rect, text, font, color, lines=1):
        """Centred text of at most `lines` lines; what does not fit is cut with dots. Returns the height used."""
        m = QFontMetrics(font)
        word = max(str(text).split() or [""], key=len)
        whole = str(text) if lines == 1 else word
        while m.horizontalAdvance(whole) > rect.width() and font.pixelSize() > ring_ui.LEAST:
            font.setPixelSize(font.pixelSize() - 1)        # package 83: a long word is written smaller, not cut
            m = QFontMetrics(font)
        if m.horizontalAdvance(whole) > rect.width() and font.bold():
            font.setBold(False)
            m = QFontMetrics(font)
        p.setFont(font)
        p.setPen(color)
        need = m.boundingRect(QRect(0, 0, int(rect.width()), ROOM), Qt.TextWordWrap, text)
        if need.height() > lines * m.height() or need.width() > rect.width():
            text = m.elidedText(text, Qt.ElideRight, int(rect.width()))
            height = m.height()
        else:
            height = need.height()
        p.drawText(QRectF(rect.x(), rect.y(), rect.width(), height), Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap, text)
        return height

    def _sector(self, p, i):
        st, lit = self.states[i], i == self.lit_index
        self.wedge(p, self.sector(i), lit, air=HALF_AIR)
        box = self.plate(i)
        ink = self._color("accent_text" if lit else "muted" if st.dim else "text")
        side = PIC * self.ring.content[0] / geo.CONTENT_W
        kind = self.circles[self.page][i]["kind"]
        face = st if st.picture or st.icon or st.mark or st.slot else st._replace(slot=si.DATA["kinds"].get(kind, ""))      # package 97: a sign, not letters
        self._picture(p, QRectF(box.center().x() - side / 2, box.y(), side, side), face, ink)
        rest = QRectF(box.x(), box.y() + side + 2, box.width(), box.height() - side - 2)
        used = self._text(p, rest, st.name, self._font("body", True), ink, lines=1 if self.lives[i] else 2)
        if self.lives[i]:
            quiet = self._color("accent_text" if lit else "warning" if st.dim else "muted")
            self._text(p, rest.adjusted(0, used, 0, 0), self.lives[i], self._font("caption"), quiet)

    def _middle(self, p):
        """The grey centre with a cross: a release or a click here cancels."""
        self.wedge(p, self.disc_path(self.ring.inner - LINE), token="muted")
        if self.again is not None:         # package 87A: what was pressed last on this menu
            return self._again(p)
        arm, c = CROSS * self.scale, self.centre
        p.setPen(QPen(self.cross_ink(), LINE + 1, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(c.x() - arm, c.y() - arm), QPointF(c.x() + arm, c.y() + arm))
        p.drawLine(QPointF(c.x() - arm, c.y() + arm), QPointF(c.x() + arm, c.y() - arm))

    def _again(self, p):
        cell, r, c = self.again[0], self.again_radius(), self.centre
        tr, session = self.win.tr, self.win.session
        st = qc.state(session, tr, session.setting("language"), cell)
        self.wedge(p, self.disc_path(r), self.on_again)
        side = min(PIC * self.scale, r)
        self._picture(p, QRectF(c.x() - side / 2, c.y() - side / 2, side, side), st,
                      self._color("accent_text" if self.on_again else "text"))

    def _dots(self, p):
        for n in range(len(self.circles) if len(self.circles) > 1 else 0):
            x = self.centre.x() + (n - (len(self.circles) - 1) / 2) * (DOT * 2)
            p.setPen(Qt.NoPen)
            p.setBrush(self._color("accent" if n == self.page else "control_outline"))
            p.drawEllipse(QPointF(x, self.centre.y() + self.ring.inner / 2 + DOT), DOT / 2, DOT / 2)

    def _side(self, p):
        rect = self.side()
        if rect is None:
            return
        title, text = self.detail()
        radius = float(self.colors.get("radius", 4))
        if skins.now() is not None:
            skins.now().sheet(p, rect.toRect(), "plate", self.devicePixelRatioF())
        else:
            p.setBrush(self._color("surface", self.alpha))
            p.setPen(QPen(self._color("control_outline"), 1))
            p.drawRoundedRect(rect, radius, radius)
        inner = rect.adjusted(PAD, PAD, -PAD, -PAD)
        head = QFontMetrics(self._font("label", True))
        p.setFont(self._font("label", True))
        p.setPen(self._color("text"))
        p.drawText(QRectF(inner.x(), inner.y(), inner.width(), head.height()), Qt.AlignLeft | Qt.AlignVCenter,
                   head.elidedText(title, Qt.ElideRight, int(inner.width())))
        card = self.number_card()
        if card is not None:
            return card_paint.paint(self, p, inner.adjusted(0, head.height() + PAD, 0, 0), card)
        p.setFont(self._font("caption"))
        p.drawText(inner.adjusted(0, head.height() + PAD, 0, 0), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, text)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0, SEEN))    # nearly nothing: a click there still comes here
        for i in range(len(self.states)):
            self._sector(p, i)
        if self.ringed:
            ring_ui.paint(self, p)
        self._middle(p)
        self._dots(p)
        self._side(p)

    def picture(self):
        """The wheel (and the plate beside it) without the empty screen round them (the report, the preview)."""
        rect = self._circle(self.far() + PAD)
        side = self.side()
        if side is not None:
            rect = rect.united(side)
        return self.grab(rect.toAlignedRect())
