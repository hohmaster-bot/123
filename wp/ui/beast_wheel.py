"""The wheel of a creature and the wheel of the skills on the screen (package 96.2): radial menus (radial_window.py) with cells of their
own. The creature: wp/app/beast_wheel.py; a throw does not switch the screen to it. The skills: the slices of a common wheel, a slice has
the frame of its rank and shows what its last throw of this round gave."""
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QApplication

from wp.app import beast_wheel as bw
from wp.app import creature_cells as cc
from wp.app import creature_view as cv
from wp.app import quick_cells as qc
from wp.app import radial as geo
from wp.app import roll_read as rr
from wp.app import roll_text as rt
from wp.app import skill_rows as sr
from wp.app.spell_reach import short_names
from wp.i18n import numbers as num
from wp.ui import creature_play as play
from wp.ui import ns_look as lk
from wp.ui import ns_number
from wp.ui import roll_copy as rc
from wp.ui import strike_paint as sp
from wp.ui.radial_paint import HALF_AIR, LINE, PAD, SEEN, SIDE_MIN
from wp.ui.radial_window import MOVED, NearCursor, Press, RadialMenu

ABILITY, SKILL = "ability:", "skill:"
NL = "\n"


class BeastWheel(RadialMenu):
    def __init__(self, win, m, items):
        super().__init__(win, m, items)
        self.cid = cc.parts(items[0]["id"])[1]
        self.spot, self.disc, self.acted, self.ringed, self.presses = None, None, False, True, 0
        self.load()

    def load(self):
        self.block = cv.card(self.win.session, self.cid)
        self.slices = bw.slices(self.win.tr, self.block) if self.block is not None else ()

    def _turn(self, page):
        self.page = 0
        room = min(self.area.width(), self.area.height()) / (2 * (bw.REACH * self.scale + PAD))
        self.disc = bw.Disc(self.scale * min(1.0, room), len(self.slices))
        if not self.moved:
            half, screen = self.far() + PAD, (0, 0, self.area.width(), self.area.height())
            x, y = geo.place((self.start.x(), self.start.y()), (half, half), screen)
            self.centre = QPointF(geo.room_beside(x, self.far(), SIDE_MIN * self.scale, screen), y)
        self.spot = None
        self.update()

    def widest(self):
        return bw.REACH * self.scale

    def far(self, _ring=None):
        return (self.disc or bw.Disc(self.scale, 0)).reach

    def lit(self):
        return self.acted or self.spot is not None

    # ------------------------------------------------------------ the presses
    def do(self, spot, keep):
        i, part = spot
        got, at = self.slices[i], self.mapToGlobal(self.centre.toPoint())
        host = Press(self, None).host
        if keep:
            self.acted = True
        else:
            self.holder.done(self)
            self._close()
        near = NearCursor(at)
        QApplication.instance().installEventFilter(near)
        try:
            out = self._throw(host.run, got, part)
        finally:
            QApplication.instance().removeEventFilter(near)
        if keep and not self.done:
            self.load()
            self.disc = self.disc._replace(count=len(self.slices))
            self.update()
        return out

    def _throw(self, run, got, part):
        win, cid, kind = self.win, self.cid, got.do[0]
        if kind == bw.SAVE:
            return play.save(win, run, cid, got.do[1])
        if kind == bw.CMB:
            return play.cmb(win, run, cid)
        i = got.do[1]
        if part == bw.HURT or not got.number:
            return play.damage(win, run, cid, i)
        self.presses += 1                      # one press = one step of the undo, however many throws it makes
        key = "wheel:%s:%d:%d" % (cid, i, id(self) + self.presses)
        win.session.join_next(key)
        r = play.attack(win, run, cid, i)
        if part == bw.BOTH and (r is None or r.ok):
            win.session.join_next(key)
            return play.damage(win, run, cid, i)
        return r

    def release(self):
        if self.acted or self.spot is None or QApplication.activeModalWidget() is not None:
            return self.cancel()
        return self.do(self.spot, False)

    # ------------------------------------------------------------ the mouse
    def point(self, pos):
        if not self.moved and math.hypot(pos.x() - self.start.x(), pos.y() - self.start.y()) < MOVED:
            return None
        self.moved = True
        got = bw.at(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.disc, self.slices)
        if got != self.spot:
            self.spot = got
            self.update()
        return got

    def mouseReleaseEvent(self, event):
        self.moved = True
        if event.button() != Qt.LeftButton or self.point(event.position()) is None:
            return self.cancel_by_user()
        return self.do(self.spot, not self.staying)

    def wheelEvent(self, event):
        event.accept()

    # ------------------------------------------------------------ what is shown
    def number_card(self):
        return None

    def detail(self):
        if self.spot is None or self.block is None:
            return None
        tr, (i, part) = self.win.tr, self.spot
        got = self.slices[i]
        words = [x for x in (got.number if part != bw.HURT else "", got.hurt if part in (bw.HURT, bw.BOTH, bw.WHOLE) else "") if x]
        return "%s: %s" % (self.block["head"]["name"], got.name), NL.join([", ".join(words)] + ([got.tip] if got.tip else []))

    def _away(self, width):
        dx = math.sin(math.radians((self.spot[0] if self.spot else 0) * self.disc.step))
        return 0 if dx > 0 else self.area.width() - width

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0, SEEN))
        for i, got in enumerate(self.slices):
            self._slice(p, i, got)
        self._middle(p)
        self._side(p)
        p.end()

    def _slice(self, p, i, got):
        d, tr = self.disc, self.win.tr
        lit = self.spot[1] if self.spot is not None and self.spot[0] == i else ""
        end = d.big if got.parts else d.reach
        main = lit in (bw.BOTH, bw.WHOLE)
        p.setBrush(self._color("accent", self.alpha) if main else self._color("surface", int(self.alpha * HALF_AIR)))
        p.setPen(QPen(self._color("control_outline"), LINE))
        p.drawPath(sp.slice_of(self, d.inner, end, bw.span(d, i)))
        for part, text in ((bw.HIT, got.number), (bw.HURT, got.hurt)) if got.parts else ():
            sp._part(self, p, d.big, d.reach, bw.half(d, i, part), text, lit == part, False)
        ink = self._color("accent_text" if main else "text")
        under = tr("beast_wheel.throw") if got.parts else " ".join(x for x in (got.number, got.hurt) if x)
        bold, font = sp._font(self, sp.NAME + 1, True), sp._font(self, sp.NAME + 1)
        high = QFontMetrics(bold).height()
        c, wide = sp.room(self, d.inner, end, bw.span(d, i), 2 * high)
        sp._word(self, p, QRectF(c.x() - wide / 2, c.y() - high, wide, high), got.name, bold, ink)
        sp._word(self, p, QRectF(c.x() - wide / 2, c.y(), wide, high), under, font, ink)

    def _middle(self, p):
        """The name and the HP; a press there cancels."""
        d, c = self.disc, self.centre
        p.setBrush(self._color("background", self.alpha))
        p.setPen(QPen(self._color("control_outline"), LINE))
        p.drawEllipse(self._circle(d.middle))
        if self.block is None:
            return
        h = self.block["head"]
        font, plain = sp._font(self, sp.NAME + 1, True), sp._font(self)
        high, wide = QFontMetrics(font).height(), 1.7 * d.middle
        sp._word(self, p, QRectF(c.x() - wide / 2, c.y() - high, wide, high), short_names([h["name"]])[0], font, self._color("text"))
        sp._word(self, p, QRectF(c.x() - wide / 2, c.y(), wide, high), num.of(h["hp"], h["hp_max"]), plain, self._color("text"))
        last = rr.of_creature(self.win.tr, self.win.session, self.cid)
        if last:
            sp._word(self, p, QRectF(c.x() - wide * 0.4, c.y() + high, wide * 0.8, high), last.rpartition(": ")[2], plain, self._color("muted"))


class SkillWheel(RadialMenu):
    """The skills of "Mine", then the six characteristics; a choice is the throw, as on the tab of the skills."""

    def __init__(self, win, m, items):
        self.tiers = {}
        super().__init__(win, m, items)

    def _turn(self, page):
        session = self.win.session
        rows = self.rows = {r.sid: r for r in sr.every(session, lambda sid: sid)}
        self.tiers = {sid: sr.rank(r.tier) for sid, r in rows.items()}
        self.numbers = dict({SKILL + sid: r.number for sid, r in rows.items()}, **{ABILITY + a: n for a, n in sr.stats(session)})
        super()._turn(page)
        self.states = tuple(qc.State(c["name"], text=self.win.tr("card.left_throws")) for c in self.circles[self.page])
        self.lives = tuple(rr.tail(session, (self.key(c),), num.signed(self.numbers.get(self.key(c), 0)) or "+0") for c in self.circles[self.page])
        self.update()

    @staticmethod
    def key(cell):
        return cell["id"] if cell["kind"] == qc.BONUS else SKILL + cell["id"]

    def press_cell(self, cell):
        self._remember(cell)
        win = self.win
        self.holder.done(self)
        self._close()
        name = win.tr("ns.skills.check", name=cell["name"]) if cell["kind"] == qc.BONUS else cell["name"]
        row = self.rows.get(cell["id"])
        if row is not None and not row.there and cell["kind"] == qc.SKILL:      # not on the sheet: the bare number, as on the tab
            return rc.put(win, rt.plain_check(name, row.number, "", rc.fmt(win.session)), rc.short(name, row.number), rr.Press(key=(self.key(cell),), name=name))
        return ns_number.throw(win, self.key(cell), name)

    def detail(self):
        i = self.lit_index
        return None if i is None else (self.states[i].name, self.lives[i])

    def _picture(self, p, box, st, ink):
        """No picture: the number stands in its place, large."""

    def _sector(self, p, i):
        super()._sector(p, i)
        tier = self.tiers.get(self.circles[self.page][i]["id"], "")
        if tier:
            box, pad = self.plate(i), PAD
            lk.rank(p, box.adjusted(-pad, pad, pad, -pad), tier)
