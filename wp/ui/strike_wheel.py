"""The wheel of the attacks on the screen (package 87B B-1.8; wp/app/strike_wheel.py): a radial menu (radial_window.py) with its
own cells. While the key is held a click does its one thing and the wheel stays; after a click the release of the key does
nothing more, so no roll is thrown twice. A release over a part = its throw, over nothing or over the middle nothing. The
mouse wheel and the right button go to the next thing one can strike with (free, no command); the middle button opens the
small menu of the attack. Drawing: strike_paint.py."""
import math

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication, QMenu

from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import radial as geo
from wp.app import radial_data as rm
from wp.app import strike_wheel as sw
from wp.app import strikes as st
from wp.ui import attack_list
from wp.ui import roll_copy as rc
from wp.ui import strike_paint
from wp.ui.radial_paint import PAD, SIDE_MIN, TEXT_MAX
from wp.ui.radial_window import MOVED, NearCursor, Press, RadialMenu

NL = "\n"
TIPS = {sw.BOTH: "strike.wheel.both_tip", sw.HIT: "strike.wheel.hit_tip", sw.HURT: "strike.wheel.hurt_tip"}
BOOST_TIPS = {sw.BOTH: "strike.wheel.boost_both_tip", sw.HIT: "strike.wheel.boost_hit_tip"}


class StrikeWheel(RadialMenu):
    def __init__(self, win, m, items):
        super().__init__(win, m, items)
        self.spot, self.held_cell, self.acted, self.disc, self.last_pos = sw.Spot(), None, False, None, None
        self.ringed = True                 # the plate stands beside the whole wheel
        self.arm = None
        self.load()

    # ------------------------------------------------------------ what it holds
    def load(self):
        """The things, the attacks of the shown one and the middle of this moment (again after every press)."""
        session, tr = self.win.session, self.win.tr
        self.arms = sw.arms(session, tr)
        got = sw.repeat(session, tr, self.arms)
        now = self.arm.rid if self.arm is not None else got[1].rid if got else ""
        self.arm = next((a for a in self.arms if a.rid == now), self.arms[0] if self.arms else None)
        self.again = got if rm.repeats(self.menu_record) else None
        self.fresh = st.last(tr, session) is not None        # is there an attack whose damage is not thrown for sure?
        self._fill()

    def _fill(self):
        self.pages = sw.pages(sw.cells(self.win.session, self.win.tr, self.arm))
        self.page %= len(self.pages)
        self.cells = self.pages[self.page]
        if self.disc is not None:
            self.disc = self.disc._replace(count=len(self.cells))
        self.held_cell = None if self.held_cell is None or self.held_cell >= len(self.cells) else self.held_cell

    def next_arm(self, by=1):
        """The next thing one can strike with; no command, no action."""
        if len(self.arms) < 2:
            return None
        self.arm = self.arms[(self.arms.index(self.arm) + by) % len(self.arms)]
        self.page = 0
        self._fill()
        self._look(self.last_pos)
        self.update()
        return self.arm

    def turn(self):
        """The cell "more": the next page of the attacks."""
        self.page = (self.page + 1) % len(self.pages)
        self.held_cell = None
        self._fill()
        self._look(self.last_pos)
        self.update()

    def _turn(self, page):
        self.page = page % len(self.pages)
        self.cells = self.pages[self.page]
        room = min(self.area.width(), self.area.height()) / (2 * (sw.REACH * self.scale + PAD))
        self.disc = sw.Disc(self.scale * min(1.0, room), len(self.cells))
        if not self.moved:
            half, screen = self.far() + PAD, (0, 0, self.area.width(), self.area.height())
            x, y = geo.place((self.start.x(), self.start.y()), (half, half), screen)
            self.centre = QPointF(geo.room_beside(x, self.far(), SIDE_MIN * self.scale, screen), y)
        self.spot, self.held_cell = sw.Spot(), None
        self.update()

    def widest(self):
        return sw.REACH * self.scale

    def far(self, _ring=None):
        return (self.disc or sw.Disc(self.scale, 0)).reach

    def lit(self):
        return self.acted or self.spot.zone in (sw.CELL, sw.RING)

    def is_more(self, cell):
        return cell.key[0] == sw.MORE

    def chosen(self):
        """(cell, arm, part, boost or None) under the mouse; None = nothing."""
        s = self.spot
        if s.zone == sw.MIDDLE:
            return self.again + (s.part, None) if self.again and s.part else None
        if s.zone not in (sw.CELL, sw.RING) or self.arm is None:
            return None
        cell = self.cells[s.cell]
        return cell, self.arm, s.part, cell.boosts[s.boost] if s.zone == sw.RING else None

    # ------------------------------------------------------------ the presses
    def _host(self):
        return Press(self, None).host

    def _throw(self, host, cell, arm, part, boost):
        win, run, key, rid = self.win, host.run, cell.key, arm.rid
        what, oid = ("maneuver", key[1]) if key[0] == sw.SPECIAL else ("attack", rid)
        extra = boost.sids if boost is not None else ()
        if what == "maneuver" and not cell.hit:            # it rolls nothing: its text, its price and its damage are one press
            return rc.copy_maneuver(win, oid, run=run, record=rid)
        if part == sw.BOTH and len(cell.halves) == 1:      # only one of the two is there
            part = cell.halves[0]
        if part == sw.HURT:
            return rc.row_damage(win, run, what, oid, rid, extra, way=cell.way if what == "attack" else None)
        ways = {"alone": part == sw.HIT, "both": part == sw.BOTH, "extra": extra}
        if what == "maneuver":
            return rc.copy_maneuver(win, oid, run=run, record=rid, **ways)
        if part == sw.BOTH and not win.session.setting("roll_button_copies"):
            return run("use_attack", rid=rid, **({"way": cell.way} if cell.way else {}))
        return rc.copy_attack(win, run, rid, cell.way, **ways)

    def _asks(self, cell, part):
        """Does this press open a question? Then the wheel must not lie over it."""
        if cell.key[0] != sw.SPECIAL or part == sw.HURT:
            return False
        row = rc.maneuver_of(self.win.session, cell.key[1])
        return bool(row and row["targets"])

    def do(self, got, keep):
        """The press of (cell, arm, part, boost); keep = the key is still held: the wheel stays."""
        cell, arm, part, boost = got
        host, at = self._host(), self.mapToGlobal(self.centre.toPoint())
        if cell.why:                           # grey: nothing happens, the reason is said
            if not keep:
                self._leave()
            return host.say("%s: %s" % (cell.name, cell.why))
        if boost is not None and boost.why:    # package 88: a grey add-on does nothing
            if not keep:
                self._leave()
            return host.say("%s: %s" % (boost.name, boost.why))
        keep = keep and not self._asks(cell, part)
        if keep:
            self.acted = True
        else:
            self._leave()
        near = NearCursor(at)
        QApplication.instance().installEventFilter(near)
        try:
            out = self._throw(host, cell, arm, part, boost)
        finally:
            QApplication.instance().removeEventFilter(near)
        if keep and not self.done:
            self.load()
            self._look(self.last_pos)
            self.update()
        return out

    def _leave(self):
        self.holder.done(self)
        self._close()

    def release(self):
        """The key is up: what is lit, unless a click did something already; nothing in the middle."""
        got = self.chosen()
        if self.acted or got is None or self.spot.zone == sw.MIDDLE or QApplication.activeModalWidget() is not None:
            return self.cancel()
        return self.cancel() if self.is_more(got[0]) else self.do(got, False)

    # ------------------------------------------------------------ the mouse
    def _look(self, pos):
        if pos is not None:
            self.spot = sw.at(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.disc, self.cells, self.held_cell,
                              self.again[0] if self.again else None)
            self.held_cell = self.spot.cell if self.spot.cell >= 0 else None

    def point(self, pos):
        if not self.moved and math.hypot(pos.x() - self.start.x(), pos.y() - self.start.y()) < MOVED:
            return None
        self.moved, self.last_pos = True, pos
        before = self.spot
        self._look(pos)
        if self.spot != before:
            self.update()
        return self.spot

    def mouseReleaseEvent(self, event):
        pos = event.position()
        self.moved = True
        self.point(pos)
        if sw.outside(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.disc):
            return self.cancel_by_user()
        if event.button() == Qt.RightButton:
            return self.next_arm()
        got = self.chosen()
        if event.button() == Qt.MiddleButton:
            return self.context(got[0], got[1]) if got is not None and not self.is_more(got[0]) else None
        if got is None:                        # the cross of the middle cancels; beside the parts nothing
            return self.cancel_by_user() if self.spot.zone == sw.MIDDLE else None
        if self.is_more(got[0]):
            return self.turn()
        return self.do(got, not self.staying)

    def wheelEvent(self, event):
        turn = event.angleDelta().y()
        if turn:
            self.next_arm(1 if turn < 0 else -1)

    def context(self, cell, arm):
        """The middle button: the star, out of the wheel, the picture, the copy and the free attack of the weapon; {key:
        action}."""
        win, host = self.win, self._host()
        self._leave()
        menu, acts = QMenu(win), {}
        menu.setAttribute(Qt.WA_DeleteOnClose)
        if cell.key[0] == sw.SPECIAL:
            mid = cell.key[1]
            on = qm.is_favorite(win.session, mid)
            acts["star"] = menu.addAction(win.tr("radial.unstar" if on else "radial.star"))
            acts["star"].triggered.connect(lambda _=False: host.run("set_favorite", kind="maneuver", oid=mid, on=not on))
        if cell.key[0] != sw.ORDINARY:
            acts["out"] = menu.addAction(win.tr("radial.take_out"))
            acts["out"].triggered.connect(lambda _=False: win.session_settings("menu_outer_off", key=cell.out, name=cell.name))
        quick = {"kind": qc.ATTACK, "id": arm.rid, "name": arm.name}
        for key, text, do, may in rc.cell_extras(win, host.run, quick):
            acts[key] = menu.addAction(text)
            acts[key].setEnabled(may)
            acts[key].triggered.connect(lambda _=False, run=do: run())
        win.radial_ways, win.radial_menu_shown = acts, menu
        if not win.quiet:
            menu.popup(QCursor.pos())
        return acts

    # ------------------------------------------------------------ what is shown
    def detail(self):
        tr, got = self.win.tr, self.chosen()
        if got is None:
            return None
        cell, arm, part, boost = got
        if self.is_more(cell):
            return self.more_words(cell), ""
        title = "%s: %s" % (cell.name, arm.name)
        if self.spot.zone == sw.MIDDLE:
            title = tr("strike.wheel.again", name=title)
        if part == sw.BOTH and len(cell.halves) == 1:
            part = cell.halves[0]
        lines = [cell.why, cell.price]
        if boost is not None:
            title += ", " + boost.name
            lines += [boost.why, tr("strike.wheel.boost_on") if boost.on else ""]
            lines += [tr(BOOST_TIPS[part]) if part in BOOST_TIPS else tr("strike.wheel.boost_tip", text=boost.text), boost.tip]
        else:
            lines.append(tr(TIPS[part]))
        if cell.hit and part != sw.HURT:
            lines += [attack_list.hit_tip(tr, cell.row), attack_list.crit_text(tr, cell.row)]
        if cell.hurts and part != sw.HIT:
            lines += [attack_list.damage_text(tr, cell.row), attack_list.damage_tip(tr, cell.row)]
        lines.append(cell.text[:TEXT_MAX])
        if len(self.arms) > 1:
            lines.append(tr("strike.wheel.next_arm"))
        return title, NL.join(x for x in lines if x)

    def more_words(self, cell):
        return self.win.tr("strike.wheel.more", n=cell.key[1]) if cell.key[1] != "0" else self.win.tr("strike.wheel.first")

    def _away(self, width):
        dx = sw.polar(1.0, max(0, self.spot.cell) * self.disc.step)[0]
        return 0 if dx > 0 else self.area.width() - width

    def paintEvent(self, _event):
        strike_paint.paint(self)


def opened(win):
    """The open wheel of the attacks of this window, or None (for the tests and the walkthrough)."""
    menu = getattr(win, "radial", None)
    return menu if isinstance(menu, StrikeWheel) else None
