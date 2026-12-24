"""The wheel of the attacks on the screen (package 87A M6b; wp/app/strike_wheel.py): a radial menu (radial_window.py) with its
own circles. While the key is held a click does its one thing and the wheel stays; after a click the release of the key does
nothing more, so no roll is thrown twice. A release over a weapon beside its circles = the attack. The middle repeats the
last attack by its circles; a release there does nothing. Drawing: strike_paint.py."""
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


class StrikeWheel(RadialMenu):
    def __init__(self, win, m, items):
        super().__init__(win, m, items)
        self.spot, self.held_kind, self.acted, self.disc, self.last_pos = sw.Spot(), None, False, None, None
        self.ringed = True                 # the plate stands beside the whole wheel
        self.load()

    # ------------------------------------------------------------ what it holds
    def load(self):
        """The kinds, the weapons and the middle of this moment (again after every press)."""
        session, tr = self.win.session, self.win.tr
        found = sw.kinds(session, tr)
        self.pages = sw.shown(found, self.scroll)
        self.page %= len(self.pages)
        self.kinds = self.pages[self.page]
        self.again = sw.repeat(session, tr, found) if rm.repeats(self.menu_record) else None
        self.fresh = st.last(tr, session) is not None        # is there an attack whose damage is not thrown for sure?

    def _turn(self, page):
        self.page = page % len(self.pages)
        self.kinds = self.pages[self.page]
        room = min(self.area.width(), self.area.height()) / (2 * (sw.REACH * self.scale + PAD))
        self.disc = sw.Disc(self.scale * min(1.0, room), len(self.kinds))
        if not self.moved:
            half, screen = self.far() + PAD, (0, 0, self.area.width(), self.area.height())
            x, y = geo.place((self.start.x(), self.start.y()), (half, half), screen)
            self.centre = QPointF(geo.room_beside(x, self.far(), SIDE_MIN * self.scale, screen), y)
        self.spot, self.held_kind = sw.Spot(), None
        self.update()

    def widest(self):
        return sw.REACH * self.scale

    def far(self, _ring=None):
        return (self.disc or sw.Disc(self.scale, 0)).reach

    def lit(self):
        return self.acted or self.spot.zone in (sw.KIND, sw.WEAPON)

    def chosen(self):
        """(kind, weapon or None, part) under the mouse; None = nothing."""
        s = self.spot
        if s.zone == sw.MIDDLE:
            return self.again + (s.part,) if self.again and s.part else None
        if s.zone not in (sw.KIND, sw.WEAPON):
            return None
        k = self.kinds[s.kind]
        i = s.weapon if s.zone == sw.WEAPON else k.first()
        return k, None if i is None else k.weapons[i], s.part

    # ------------------------------------------------------------ the presses
    def _host(self):
        return Press(self, None).host

    def _why(self, kind, weapon):
        return kind.why or "; ".join(dict.fromkeys(w.why for w in kind.weapons if w.why)) if weapon is None else weapon.why

    def _throw(self, host, kind, weapon, part):
        win, run, key, rid = self.win, host.run, kind.key, weapon.rid
        what, oid = ("maneuver", key[1]) if key[0] == sw.SPECIAL else ("attack", rid)
        if part == sw.HURT or part.startswith(sw.BOOST):
            extra = (part[len(sw.BOOST):],) if part != sw.HURT else ()
            return rc.row_damage(win, run, what, oid, rid, extra)
        alone = part == sw.HIT
        if what == "maneuver":
            return rc.copy_maneuver(win, oid, run=run, record=rid, alone=alone)
        if key[0] == sw.ORDINARY and not alone:
            return rc.press_attack(win, run, rid)
        return rc.copy_attack(win, run, rid, "" if key[0] == sw.ORDINARY else key[0], alone)

    def _asks(self, kind, part):
        """Does this press open a question? Then the wheel must not lie over it."""
        if kind.key[0] != sw.SPECIAL or part not in ("", sw.HIT):
            return False
        row = rc.maneuver_of(self.win.session, kind.key[1])
        return bool(row and row["targets"])

    def do(self, got, keep):
        """The press of (kind, weapon, part); keep = the key is still held: the wheel stays."""
        kind, weapon, part = got
        host, at = self._host(), self.mapToGlobal(self.centre.toPoint())
        why = self._why(kind, weapon)
        if weapon is None or why:              # grey: nothing happens, the reason is said
            if not keep:
                self._leave()
            return host.say("%s: %s" % (kind.name, why))
        keep = keep and not self._asks(kind, part)
        if keep:
            self.acted = True
        else:
            self._leave()
        near = NearCursor(at)
        QApplication.instance().installEventFilter(near)
        try:
            out = self._throw(host, kind, weapon, part)
        finally:
            QApplication.instance().removeEventFilter(near)
        if keep and not self.done:
            self.load()
            self.disc = self.disc._replace(count=len(self.kinds))
            self.held_kind = None if self.held_kind is None or self.held_kind >= len(self.kinds) else self.held_kind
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
        return self.do(got, False)

    # ------------------------------------------------------------ the mouse
    def _look(self, pos):
        if pos is not None:
            self.spot = sw.at(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.disc, self.kinds, self.held_kind,
                              self.again[1] if self.again else None)
            self.held_kind = self.spot.kind if self.spot.kind >= 0 else None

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
        got = self.chosen()
        if event.button() == Qt.RightButton and got is not None and self.spot.zone != sw.MIDDLE:
            return self.context(got[0], got[1])
        beyond = sw.outside(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.disc)
        if event.button() != Qt.LeftButton or beyond or got is None and self.spot.zone == sw.MIDDLE:
            return self.cancel_by_user()
        if got is None:                        # behind the kinds, beside the weapons
            return None
        return self.do(got, not self.staying)

    def wheelEvent(self, event):
        turn = event.angleDelta().y()
        if turn and len(self.pages) > 1:
            self._turn(self.page + (1 if turn < 0 else -1))

    def context(self, kind, weapon):
        """The right button: the star, out of the wheel, the copy and the free attack of the weapon; {key: action}."""
        win, host = self.win, self._host()
        self._leave()
        menu, acts = QMenu(win), {}
        menu.setAttribute(Qt.WA_DeleteOnClose)
        if kind.key[0] == sw.SPECIAL:
            mid = kind.key[1]
            on = qm.is_favorite(win.session, mid)
            acts["star"] = menu.addAction(win.tr("radial.unstar" if on else "radial.star"))
            acts["star"].triggered.connect(lambda _=False: host.run("set_favorite", kind="maneuver", oid=mid, on=not on))
        if kind.key[0] != sw.ORDINARY:
            acts["out"] = menu.addAction(win.tr("radial.take_out"))
            acts["out"].triggered.connect(lambda _=False: win.session_settings("menu_outer_off", key=kind.way, name=kind.name))
        if weapon is not None:
            cell = {"kind": qc.ATTACK, "id": weapon.rid, "name": weapon.name}
            for key, text, do, may in rc.cell_extras(win, host.run, cell):
                acts[key] = menu.addAction(text)
                acts[key].setEnabled(may)
                acts[key].triggered.connect(lambda _=False, run=do: run())
        win.radial_ways, win.radial_menu_shown = acts, menu
        if not win.quiet:
            menu.popup(QCursor.pos())
        return acts

    # ------------------------------------------------------------ what is shown
    def detail(self):
        tr, s = self.win.tr, self.spot
        if s.zone == sw.MIDDLE:
            if not self.again or not s.part:
                return None
            kind, weapon = self.again
            title = tr("strike.wheel.again", name="%s, %s" % (kind.name, weapon.name))
        elif s.kind < 0 or s.kind >= len(self.kinds):
            return None
        else:
            kind = self.kinds[s.kind]
            weapon = kind.weapons[s.weapon] if s.zone == sw.WEAPON else None
            title = "%s: %s" % (kind.name, weapon.name) if weapon else kind.name
        lines = [self._why(kind, weapon) if weapon is None and kind.dim or weapon is not None else "", kind.price]
        if weapon is not None:
            boost = next((b for b in weapon.boosts if s.part == sw.BOOST + b[0]), None)
            if s.part == sw.HIT:
                lines.append(tr("strike.wheel.hit_tip"))
            elif boost:
                lines += [tr("strike.wheel.boost_tip", text=boost[1]), boost[2]]
            if s.part in ("", sw.HIT):
                lines += [attack_list.hit_tip(tr, weapon.row), attack_list.crit_text(tr, weapon.row)]
            if weapon.hurts and s.part != sw.HIT:
                lines += [attack_list.damage_text(tr, weapon.row), attack_list.damage_tip(tr, weapon.row)]
            lines.append(weapon.text)
        return title, NL.join(x for x in lines + [kind.text[:TEXT_MAX]] if x)

    def _away(self, width):
        dx = sw.polar(1.0, max(0, self.spot.kind) * self.disc.step)[0]
        return 0 if dx > 0 else self.area.width() - width

    def paintEvent(self, _event):
        strike_paint.paint(self)


def opened(win):
    """The open wheel of the attacks of this window, or None (for the tests and the walkthrough)."""
    menu = getattr(win, "radial", None)
    return menu if isinstance(menu, StrikeWheel) else None
