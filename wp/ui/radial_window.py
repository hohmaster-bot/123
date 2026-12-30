"""The radial menu on the screen (package 79 C; UI/DESIGN_SYSTEM.md 10.5) round the mouse. The owner's drawing: a wheel cut
into equal sectors like a cake, one sector = one item (picture, name, one line of live numbers), the lit one filled with the
accent colour, the others half-transparent; the grey middle = cancel; the lit item in full on a small plate beside the wheel.
It takes no keyboard: the program under it keeps typing. The geometry: wp/app/radial.py; what the sectors hold:
wp/app/radial_data.py; the outer ring (package 83 F): the ways of an item, wp/app/radial_ways.py, drawn by radial_ring.py;
a choice goes the way a cell of the quick panel goes (wp/ui/quick_run.py): one press for both.
Opening, pointing and cancelling change nothing.

open_menu(win, mid) -> the menu, or None (no such menu, nothing in it, a question of the program is open). The menu is a window
over the whole screen of the cursor, invisible round the wheel: the direction of the mouse chooses, a click beyond the menu
and the right button cancel, the wheel turns to the next circle. Esc is asked of Windows while the menu is open."""
import math

from PySide6.QtCore import QEvent, QObject, QPointF, QRect, Qt
from PySide6.QtGui import QCursor, QGuiApplication
from PySide6.QtWidgets import QApplication, QDialog, QMenu, QWidget

from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.app import radial as geo
from wp.app import radial_data as rm
from wp.app import quick_more as qm
from wp.app import radial_ways as rw
from wp.ui import auto_scale as asc
from wp.ui import popups
from wp.ui import radial_ring as ring_ui
from wp.ui import run_action
from wp.ui.radial_paint import PAD, SIDE_MIN, Shown
from wp.ui import lite_mode, look, quick_run
from wp.ui import overlay_win as ow
from wp.ui import roll_copy as rc
from wp.ui.quick_block import QuickBlock

NL = "\n"
AGAIN = 10                             # px at 100 %: round the circle of the repeat the middle still cancels
MOVED = 4                              # px of the mouse before a direction counts (a menu moved off an edge lights nothing)
PCT, WHITE = 100.0, 255
SIZE = "radial_size"


class WinHost:
    """The host of a press in the full window: the same message line and results as the quick access block."""
    run, show_result, say = QuickBlock.run, QuickBlock.show_result, QuickBlock.say

    def __init__(self, win):
        self.win = win

    @property
    def session(self):
        return self.win.session


class Press:
    """What wp/ui/quick_run.py needs of a quick panel, for one cell of a menu."""

    def __init__(self, menu, cell):
        win, mode = menu.win, lite_mode.of(menu.win)
        self.session, self.cell, self.hint_text = win.session, cell, ""
        self.host = mode.lite.ready(ld.QUICK) if mode.on else WinHost(win)
        self.tr = self._tr = win.tr

    def show_hint(self, _i):
        st = qc.state(self.session, self.tr, self.session.setting("language"), self.cell)
        lines = [qc.hover(self.tr, self.cell, st)] + ([self.tr("quick.roll")] if self.cell["kind"] == qc.SKILL else [])
        self.hint_text = NL.join(lines)
        return self.host.say(self.hint_text)


class NearCursor(QObject):
    """A window that a choice opens (the damage window, a question) comes up by the mouse, inside the screen."""

    def __init__(self, at):
        super().__init__()
        self.at = at

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Show and isinstance(obj, QDialog) and obj.isWindow():
            screen = QGuiApplication.screenAt(self.at) or QGuiApplication.primaryScreen()
            room, size = screen.availableGeometry(), obj.frameGeometry().size()
            x, y = geo.place((self.at.x(), self.at.y()), (size.width() / 2, size.height() / 2),
                             (room.x(), room.y(), room.width(), room.height()))
            obj.move(int(x - size.width() / 2), int(y - size.height() / 2))
        return False


def open_menu(win, mid, at=None):
    """The menu `mid` round the cursor (at: a global point, for the tests and the preview)."""
    mode, session, tr = lite_mode.of(win), win.session, win.tr
    m = rm.menu(session, mid)
    if m is None or QApplication.activeModalWidget() is not None:
        return None
    if getattr(win, "radial", None) is not None:
        win.radial.cancel()
    block = win.blocks.get("tabs")
    pages = mode.on and mode.lite.look == "panels"             # package 96: the parts at the corners have the tabs of the window, no pages
    items = rm.items(session, tr, m, lite=pages, tabs=block.open_tabs() if block is not None else ())
    if not items:
        text = tr("radial.empty", name=rm.menu_name(tr, m))
        (mode.lite if mode.on else WinHost(win)).say(text)
        return None
    menu = make(win, m, items)
    menu.open_at(QCursor.pos() if at is None else at)
    return menu


def make(win, m, items):
    """The attacks have a wheel of their own (package 87A)."""
    if m["source"] == "attacks":
        from wp.ui.strike_wheel import StrikeWheel
        return StrikeWheel(win, m, items)
    if m["source"] in (rm.SKILLS, rm.CREATURE):                    # package 96.2
        from wp.ui.beast_wheel import BeastWheel, SkillWheel
        return (SkillWheel if m["source"] == rm.SKILLS else BeastWheel)(win, m, items)
    return RadialMenu(win, m, items)


def preview(win, m, width):
    """The picture of the circle of a menu as it would be now, at most `width` px (Settings > quick access)."""
    items = rm.items(win.session, win.tr, m, lite=True)
    menu = make(win, m, items)
    far = menu.widest()
    menu.area = QRect(0, 0, int(2 * (far + PAD)), int(2 * (far + PAD)))
    menu.resize(menu.area.size())
    menu.start = QPointF(menu.area.center())
    menu._turn(0)
    shot = menu.picture()
    menu.deleteLater()
    dpr = shot.devicePixelRatio()
    shot = shot.scaledToWidth(min(shot.width(), int(width * dpr)), Qt.SmoothTransformation)
    shot.setDevicePixelRatio(dpr)
    return shot


class RadialMenu(Shown, QWidget):
    def __init__(self, win, m, items):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setMouseTracking(True)
        self.win, self.menu_record, self.mode = win, m, lite_mode.of(win)
        self.holder = self.mode.holder
        self.circles = geo.pages(items, rm.PAGE_ITEMS)
        self.page, self.lit_index, self.staying, self.moved, self.done = 0, None, False, False, False
        self.states, self.lives, self.ring = (), (), None
        self.ways_of, self.held, self.lit_way, self.ring_page = (), None, None, {}   # package 83 F
        self.scroll = rw.scrolls(win.session)             # package 84: do the pages of the outer circle turn
        self.ringed = False
        theme, mode = look.over_game(win, win.theme()), self.mode
        self.scale = mode.lite.scale if mode.on else asc.number(win.session)
        self.scale *= int(win.session.setting(SIZE)) / PCT           # package 87A: "Size of the wheel"
        self.again = self._repeated(items) if rm.repeats(m) else None
        self.on_again = False
        self.colors = look.tokens(win, theme, scale=self.scale)
        if self.colors.get("skin"):                  # package 97: what is lit has the filling "on" of the skin and its words
            self.colors["accent_text"] = self.colors["on_text"]
        opacity = (mode.on and mode.lite.profile().get("opacity")) or theme["overlay_opacity"]
        self.alpha = int(WHITE * float(opacity) / PCT)

    # ------------------------------------------------------------ the repeat in the middle (package 87A)
    def _repeated(self, items):
        """(cell, way or None) pressed last on this menu while it is still there."""
        got = getattr(self.win, "radial_last", {}).get(self.menu_record["id"])
        return got if got and any((c["kind"], c["id"]) == (got[0]["kind"], got[0]["id"]) for c in items) else None

    def _remember(self, cell, way=None):
        self.win.radial_last = dict(getattr(self.win, "radial_last", {}), **{self.menu_record["id"]: (cell, way)})

    def again_radius(self):
        return self.ring.inner - AGAIN * self.scale

    def widest(self):
        """The radius of the wheel as it opens (the picture in the settings)."""
        half = geo.wheel(len(self.circles[0]), self.scale).half[0]
        ways = any(rw.of(self.win.session, self.win.tr, c) for c in self.circles[0])
        return half + geo.BAND * self.scale if ways else half

    # ------------------------------------------------------------ open and close
    def open_at(self, at):
        screen = QGuiApplication.screenAt(at) or QGuiApplication.primaryScreen()
        area = screen.geometry()
        self.setScreen(screen)
        self.setGeometry(area)
        self.area = area
        self.start = QPointF(at - area.topLeft())
        self._turn(0)
        self.win.radial = self
        self.mode.hotkeys.escape.connect(self.cancel_by_user)
        self.mode.hotkeys.watch_escape(True)
        self.show()
        if ow.WINDOWS and QGuiApplication.platformName() == "windows":
            ow.lift(self)

    def _turn(self, page):
        """The wheel `page`: its sectors, their numbers, where it stands (again on the screen of the cursor)."""
        session, tr = self.win.session, self.win.tr
        lang = session.setting("language")
        self.page = page % len(self.circles)
        cells = self.circles[self.page]
        self.states = tuple(qc.state(session, tr, lang, c) for c in cells)
        self.lives = tuple(rm.live(session, tr, c, st) for c, st in zip(cells, self.states))
        self.ways_of = tuple(rw.of(session, tr, c) for c in cells)
        self.held, self.lit_way, self.ring_page = None, None, {}
        self.ringed = any(self.ways_of)
        ring = geo.wheel(len(cells), self.scale)
        fit = min(1.0, min(self.area.width(), self.area.height()) / (2 * (self.far(ring) + PAD)))
        if fit < 1.0:                  # a large interface scale on a small screen
            ring = geo.wheel(len(cells), self.scale * fit)
        self.ring = ring
        if not self.moved:
            half, screen = self.far(ring) + PAD, (0, 0, self.area.width(), self.area.height())
            x, y = geo.place((self.start.x(), self.start.y()), (half, half), screen)
            if self.ringed:            # the plate must not cover the outer ring
                x = geo.room_beside(x, self.far(ring), SIDE_MIN * self.scale, screen)
            self.centre = QPointF(x, y)
        self.lit_index = None
        self.update()

    def far(self, ring=None):
        """The radius of all that is drawn round the centre."""
        ring = ring or self.ring
        return geo.reach(ring) if self.ringed else ring.outer

    def _close(self):
        if self.done:
            return False
        self.done = True
        self.mode.hotkeys.escape.disconnect(self.cancel_by_user)
        self.mode.hotkeys.watch_escape(False)
        if getattr(self.win, "radial", None) is self:
            self.win.radial = None
        self.holder.done(self)             # whoever closed it (another menu too): the key still held lets it go (89A)
        self.hide()
        self.deleteLater()
        return True

    # ------------------------------------------------------------ what the key and the mouse say
    def lit(self):
        return self.lit_index is not None

    def stay(self):
        self.staying = True
        return True

    def cancel(self):
        return self._close()

    def cancel_by_user(self):
        """Esc, the right button, a click beyond the menu."""
        self.holder.done(self)
        return self._close()

    def release(self):
        """The key is up: what is lit, or nothing (also when a question of the program came up meanwhile)."""
        if self.lit_index is None or QApplication.activeModalWidget() is not None:
            return self.cancel()
        if self.lit_way is not None:
            return self.choose_way(self.lit_index, self.lit_way)
        return self.choose(self.lit_index)

    def cells_of(self, i):
        """The cells of the sector i on the screen: the ways of its ring page."""
        found = ring_ui.pages(self, i)
        if not found:
            return ()
        if ring_ui.aimed(self, i):             # package 96.2: whom the spell is cast on
            return geo.places(self.ring, i, rw.widths(self.ways_of[i]), rw.middle(self.ways_of[i]))
        if ring_ui.halved(self, i):
            return geo.halves(self.ring, i, len(found[0]))
        return geo.row(self.ring, i, len(found[self.ring_page.get(i, 0) % len(found)]), ring_ui.arc(self, i))

    def way(self, i, k):
        found = ring_ui.pages(self, i)
        return found[self.ring_page.get(i, 0) % len(found)][k]

    def choose_way(self, i, k):
        """A cell of the outer ring: its press; a grey one does nothing but say why."""
        way, cell = self.way(i, k), self.circles[self.page][i]
        win, at = self.win, self.mapToGlobal(self.centre.toPoint())
        press = Press(self, cell)
        self.holder.done(self)
        self._close()
        if way.dim:
            return press.host.say("%s: %s" % (way.name, way.why))
        self._remember(cell, way)
        near = NearCursor(at)
        QApplication.instance().installEventFilter(near)
        try:
            return ring_ui.press(win, press.host.run, way)
        finally:
            QApplication.instance().removeEventFilter(near)

    def choose(self, i):
        """The same press as a click on a cell of the quick panel; the menu is gone first."""
        return self.press_cell(self.circles[self.page][i])

    def press_cell(self, cell):
        self._remember(cell)
        win, at = self.win, self.mapToGlobal(self.centre.toPoint())
        self.holder.done(self)
        self._close()
        near = NearCursor(at)
        QApplication.instance().installEventFilter(near)
        try:
            if cell["kind"] == qc.SPELL and any(w.do[0] in rw.WHOM for w in rw.of(win.session, win.tr, cell)):
                from wp.ui import cast_ui      # package 96.2: the inner part = on the hero himself, as the button "Cast"
                return cast_ui.cast(win, Press(self, cell).host.run, cell["id"])
            if cell["kind"] == qc.SPELL and rw.of(win.session, win.tr, cell):      # package 87B: the roll and the damage
                return run_action.cast(win, win.session, win.tr, Press(self, cell).host.run, cell["id"], both=True)[1]
            return quick_run.press(Press(self, cell), 0, cell)
        finally:
            QApplication.instance().removeEventFilter(near)

    def repeat(self):
        """A click on the middle: what was pressed last on this menu."""
        cell, way = self.again
        if way is None:
            return self.press_cell(cell)
        now = next((w for w in rw.of(self.win.session, self.win.tr, cell) if w.do == way.do), way)
        press = Press(self, cell)
        self.holder.done(self)
        self._close()
        return press.host.say("%s: %s" % (now.name, now.why)) if now.dim else ring_ui.press(self.win, press.host.run, now)

    def cell_menu(self, i, k):
        """The right button on a cell of an attack: the cell itself, the copy and the free attack of its weapon."""
        cell, way, win = self.circles[self.page][i], self.way(i, k), self.win
        press = Press(self, cell)
        self.holder.done(self)
        self._close()
        menu, acts = QMenu(win), {}
        menu.setAttribute(Qt.WA_DeleteOnClose)
        acts["way"] = menu.addAction(way.name)
        acts["way"].setEnabled(not way.dim)
        acts["way"].triggered.connect(lambda _=False: ring_ui.press(win, press.host.run, way))
        if way.do[0] in (rw.SPECIAL, rw.MANEUVER):               # package 84: the star, out of the circle
            mid = way.do[1]
            on = qm.is_favorite(win.session, mid)
            acts["star"] = menu.addAction(win.tr("radial.unstar" if on else "radial.star"))
            acts["star"].triggered.connect(lambda _=False: press.host.run(
                "set_favorite", kind="maneuver", oid=mid, on=not on))
        acts["out"] = menu.addAction(win.tr("radial.take_out"))
        acts["out"].triggered.connect(lambda _=False: win.session_settings(
            "menu_outer_off", key=rw.key_of(way), name=way.name))
        if cell["kind"] == qc.ATTACK:
            for key, text, do, may in rc.cell_extras(win, press.host.run, cell):
                acts[key] = menu.addAction(text)
                acts[key].setEnabled(may)
                acts[key].triggered.connect(lambda _=False, run=do: run())
        win.radial_ways, win.radial_menu_shown = acts, menu
        if not win.quiet:
            popups.menu(menu, popups.pressed(win), win)
        return acts

    def ways(self, i):
        """The small menu of an attack: the attack itself, its copy, the free attack; {key: action}."""
        cell, win = self.circles[self.page][i], self.win
        press = Press(self, cell)
        self.holder.done(self)
        self._close()
        menu, acts = QMenu(win), {}
        menu.setAttribute(Qt.WA_DeleteOnClose)
        acts["attack"] = menu.addAction(win.tr("attack.ordinary"))
        acts["attack"].triggered.connect(lambda _=False: quick_run.press(press, 0, cell))
        for key, text, do, may in rc.cell_extras(win, press.host.run, cell):
            acts[key] = menu.addAction(text)
            acts[key].setEnabled(may)
            acts[key].triggered.connect(lambda _=False, run=do: run())
        win.radial_ways, win.radial_menu_shown = acts, menu
        if not win.quiet:
            popups.menu(menu, popups.pressed(win), win)
        return acts

    def point(self, pos):
        """The mouse is at `pos` (of this window): the item in its direction is lit."""
        if not self.moved and math.hypot(pos.x() - self.start.x(), pos.y() - self.start.y()) < MOVED:
            return None
        self.moved = True
        dx, dy = pos.x() - self.centre.x(), pos.y() - self.centre.y()
        over = self.again is not None and math.hypot(dx, dy) <= self.again_radius()
        if over != self.on_again:
            self.on_again = over
            self.update()
        if self.ringed:
            self.held, got, way = geo.move(dx, dy, self.ring, self.held, self.cells_of)
        else:
            got, way = geo.pick(dx, dy, self.ring), None
        if (got, way) != (self.lit_index, self.lit_way):
            self.lit_index, self.lit_way = got, way
            self.update()
        return got

    def mouseMoveEvent(self, event):
        self.point(event.position())

    def mousePressEvent(self, event):
        self.point(event.position())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.RightButton and self.point(event.position()) is not None:
            if self.lit_way is not None:           # a cell of the outer circle
                return self.cell_menu(self.lit_index, self.lit_way)
            if self.circles[self.page][self.lit_index]["kind"] == qc.ATTACK:
                return self.ways(self.lit_index)   # package 79b F: the other way of an attack
        if event.button() != Qt.LeftButton:
            return self.cancel_by_user()
        pos = event.position()
        if geo.outside(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.ring, self.ringed):
            return self.cancel_by_user()
        self.moved = True
        self.point(pos)
        if self.on_again:
            return self.repeat()
        if self.lit_index is None:
            return self.cancel_by_user()
        if self.lit_way is None:
            return self.choose(self.lit_index)
        way = self.way(self.lit_index, self.lit_way)
        if way.dim:                    # a grey cell: nothing happens, the reason is said
            return Press(self, self.circles[self.page][self.lit_index]).host.say("%s: %s" % (way.name, way.why))
        self.holder.done(self)
        return self.choose_way(self.lit_index, self.lit_way)

    def wheelEvent(self, event):
        turn = event.angleDelta().y()
        if not turn:
            return
        by = 1 if turn < 0 else -1
        i = self.held                  # over the outer ring: its cells go to further pages
        if i is not None and len(ring_ui.pages(self, i)) > 1:
            self.ring_page[i] = (self.ring_page.get(i, 0) + by) % len(ring_ui.pages(self, i))
            self.lit_way = None
            self.point(event.position())
            return self.update()
        if len(self.circles) > 1:
            self._turn(self.page + by)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.cancel_by_user()
