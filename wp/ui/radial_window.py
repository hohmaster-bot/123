"""The radial menu on the screen (package 79 C; UI/DESIGN_SYSTEM.md 10.5) round the mouse. The owner's drawing: a wheel cut
into equal sectors like a cake, one sector = one item (picture, name, one line of live numbers), the lit one filled with the
accent colour, the others half-transparent; the grey middle = cancel; the lit item in full on a small plate beside the wheel.
It takes no keyboard: the program under it keeps typing. The geometry: wp/app/radial.py; what the sectors hold:
wp/app/radial_data.py; a choice goes the way a cell of the quick panel goes (wp/ui/quick_run.py): one press for both.
Opening, pointing and cancelling change nothing.

open_menu(win, mid) -> the menu, or None (no such menu, nothing in it, a question of the program is open). The menu is a window
over the whole screen of the cursor, invisible round the wheel: the direction of the mouse chooses, a click beyond the menu
and the right button cancel, the wheel turns to the next circle. Esc is asked of Windows while the menu is open."""
import math
import re

from PySide6.QtCore import QEvent, QObject, QPointF, QRect, QRectF, Qt
from PySide6.QtGui import (QColor, QCursor, QFont, QFontMetrics, QGuiApplication, QPainter, QPainterPath, QPen,
                           QPixmap)
from PySide6.QtWidgets import QApplication, QDialog, QMenu, QWidget

from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import radial as geo
from wp.app import radial_data as rm
from wp.ui import attack_list
from wp.ui import components as cp
from wp.ui import lite_mode, look, quick_run
from wp.ui import overlay_win as ow
from wp.ui import roll_copy as rc
from wp.ui import icons as ui_icons
from wp.ui import slot_icons as si
from wp.ui import tab_logic as tl
from wp.ui.quick_block import QuickBlock

NL = "\n"
MOVED = 4                              # px of the mouse before a direction counts (a menu moved off an edge lights nothing)
PIC = 32                               # px at 100 %: the picture of a sector
SIDE_W = 300                           # px at 100 %: the plate with the details beside the wheel
HALF_AIR = 0.75                        # a sector that is not lit has this much of the overlay opacity: half-transparent
LINE, CROSS = 2, 9                     # px: the lines of the wheel, half the cross of the middle
PAD, DOT, SEEN = 6, 7, 1               # the air inside a plate, a page dot, the alpha of the screen round the wheel
QUARTER = 90.0
ROOM = 100000                          # px: "as high as the text is"
PCT, WHITE = 100.0, 255
TEXT_MAX = 600                         # letters of a description in the middle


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
    items = rm.items(session, tr, m, lite=mode.on, tabs=block.open_tabs() if block is not None else ())
    if not items:
        text = tr("radial.empty", name=rm.menu_name(tr, m))
        (mode.lite if mode.on else WinHost(win)).say(text)
        return None
    menu = RadialMenu(win, m, items)
    menu.open_at(QCursor.pos() if at is None else at)
    return menu


def letters(name):
    """The first letters of the first two words."""
    return "".join(w[0] for w in re.findall(r"\w+", str(name))[:2]).upper()


def preview(win, m, width):
    """The picture of the circle of a menu as it would be now, at most `width` px (Settings > quick access)."""
    items = rm.items(win.session, win.tr, m, lite=True)
    menu = RadialMenu(win, m, items)
    half = geo.wheel(len(menu.circles[0]), menu.scale).half
    menu.area = QRect(0, 0, int(2 * (half[0] + PAD)), int(2 * (half[1] + PAD)))
    menu.resize(menu.area.size())
    menu.start = QPointF(menu.area.center())
    menu._turn(0)
    shot = menu.picture()
    menu.deleteLater()
    dpr = shot.devicePixelRatio()
    shot = shot.scaledToWidth(min(shot.width(), int(width * dpr)), Qt.SmoothTransformation)
    shot.setDevicePixelRatio(dpr)
    return shot


class RadialMenu(QWidget):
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
        theme, mode = win.theme(), self.mode
        self.scale = mode.lite.scale if mode.on else float(win.session.setting("ui_scale"))
        self.colors = look.tokens(win, theme, scale=self.scale)
        opacity = (mode.on and mode.lite.profile().get("opacity")) or theme["overlay_opacity"]
        self.alpha = int(WHITE * float(opacity) / PCT)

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
        ring = geo.wheel(len(cells), self.scale)
        fit = min(1.0, min(self.area.width(), self.area.height()) / (2 * (ring.outer + PAD)))
        if fit < 1.0:                  # a large interface scale on a small screen
            ring = geo.wheel(len(cells), self.scale * fit)
        self.ring = ring
        if not self.moved:
            x, y = geo.place((self.start.x(), self.start.y()), (ring.outer + PAD, ring.outer + PAD),
                             (0, 0, self.area.width(), self.area.height()))
            self.centre = QPointF(x, y)
        self.lit_index = None
        self.update()

    def _close(self):
        if self.done:
            return False
        self.done = True
        self.mode.hotkeys.escape.disconnect(self.cancel_by_user)
        self.mode.hotkeys.watch_escape(False)
        if getattr(self.win, "radial", None) is self:
            self.win.radial = None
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
        """The key is up: the lit item, or nothing (also when a question of the program came up meanwhile)."""
        if self.lit_index is None or QApplication.activeModalWidget() is not None:
            return self.cancel()
        return self.choose(self.lit_index)

    def choose(self, i):
        """The same press as a click on a cell of the quick panel; the menu is gone first."""
        cell = self.circles[self.page][i]
        win, at = self.win, self.mapToGlobal(self.centre.toPoint())
        self.holder.done(self)
        self._close()
        near = NearCursor(at)
        QApplication.instance().installEventFilter(near)
        try:
            return quick_run.press(Press(self, cell), 0, cell)
        finally:
            QApplication.instance().removeEventFilter(near)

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
            menu.popup(QCursor.pos())
        return acts

    def point(self, pos):
        """The mouse is at `pos` (of this window): the item in its direction is lit."""
        if not self.moved and math.hypot(pos.x() - self.start.x(), pos.y() - self.start.y()) < MOVED:
            return None
        self.moved = True
        got = geo.pick(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.ring)
        if got != self.lit_index:
            self.lit_index = got
            self.update()
        return got

    def mouseMoveEvent(self, event):
        self.point(event.position())

    def mousePressEvent(self, event):
        self.point(event.position())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.RightButton and self.point(event.position()) is not None \
                and self.circles[self.page][self.lit_index]["kind"] == qc.ATTACK:
            return self.ways(self.lit_index)       # package 79b F: the other way of an attack
        if event.button() != Qt.LeftButton:
            return self.cancel_by_user()
        pos = event.position()
        if geo.outside(pos.x() - self.centre.x(), pos.y() - self.centre.y(), self.ring):
            return self.cancel_by_user()
        self.moved = True
        self.point(pos)
        return self.cancel_by_user() if self.lit_index is None else self.choose(self.lit_index)

    def wheelEvent(self, event):
        if len(self.circles) > 1 and event.angleDelta().y():
            self._turn(self.page + (1 if event.angleDelta().y() < 0 else -1))

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.cancel_by_user()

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
        if i is None:
            return None
        cell, st = self.circles[self.page][i], self.states[i]
        if cell["kind"] == qc.ATTACK:
            r = next((r for r in qm.attacks(self.win.session) if r["id"] == cell["id"]), None)
            if r is not None:
                return st.name, NL.join((attack_list.hit_tip(tr, r), attack_list.crit_text(tr, r), "",
                                         attack_list.damage_text(tr, r), attack_list.damage_tip(tr, r)))
        lines = [tr("quick.kind." + cell["kind"]) if not st.unknown else "", self.lives[i], st.why if st.why != self.lives[i] else "",
                 st.text[:TEXT_MAX]]
        return st.name, NL.join(x for x in lines if x)

    def side(self):
        """Where the plate with the details stands (beside the wheel, on the screen); None while there is none."""
        got = self.detail()
        if got is None:
            return None
        width = int(SIDE_W * self.scale)
        head = QFontMetrics(self._font("label", True)).height()
        body = QFontMetrics(self._font("caption")).boundingRect(
            QRect(0, 0, width - 2 * PAD, ROOM), Qt.TextWordWrap, got[1]).height()
        height = min(self.area.height(), head + body + 3 * PAD)
        x, y = geo.beside((self.centre.x(), self.centre.y()), self.ring, (width, height),
                          (0, 0, self.area.width(), self.area.height()))
        return QRectF(x, y, width, height)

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
        p.setFont(font)
        p.setPen(color)
        m = QFontMetrics(font)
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
        p.setBrush(self._color("accent", self.alpha) if lit else self._color("surface", int(self.alpha * HALF_AIR)))
        p.setPen(QPen(self._color("control_outline"), LINE))
        p.drawPath(self.sector(i))
        box = self.plate(i)
        ink = self._color("accent_text" if lit else "muted" if st.dim else "text")
        side = PIC * self.ring.content[0] / geo.CONTENT_W
        self._picture(p, QRectF(box.center().x() - side / 2, box.y(), side, side), st, ink)
        rest = QRectF(box.x(), box.y() + side + 2, box.width(), box.height() - side - 2)
        used = self._text(p, rest, st.name, self._font("body", True), ink, lines=1 if self.lives[i] else 2)
        if self.lives[i]:
            quiet = self._color("accent_text" if lit else "warning" if st.dim else "muted")
            self._text(p, rest.adjusted(0, used, 0, 0), self.lives[i], self._font("caption"), quiet)

    def _middle(self, p):
        """The grey centre with a cross: a release or a click here cancels."""
        p.setBrush(self._color("muted", self.alpha))
        p.setPen(QPen(self._color("control_outline"), LINE))
        p.drawEllipse(self._circle(self.ring.inner - LINE))
        arm, c = CROSS * self.scale, self.centre
        p.setPen(QPen(self._color("background"), LINE + 1, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(c.x() - arm, c.y() - arm), QPointF(c.x() + arm, c.y() + arm))
        p.drawLine(QPointF(c.x() - arm, c.y() + arm), QPointF(c.x() + arm, c.y() - arm))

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
        p.setBrush(self._color("surface", self.alpha))
        p.setPen(QPen(self._color("control_outline"), 1))
        p.drawRoundedRect(rect, radius, radius)
        inner = rect.adjusted(PAD, PAD, -PAD, -PAD)
        head = QFontMetrics(self._font("label", True))
        p.setFont(self._font("label", True))
        p.setPen(self._color("text"))
        p.drawText(QRectF(inner.x(), inner.y(), inner.width(), head.height()), Qt.AlignLeft | Qt.AlignVCenter,
                   head.elidedText(title, Qt.ElideRight, int(inner.width())))
        p.setFont(self._font("caption"))
        p.drawText(inner.adjusted(0, head.height() + PAD, 0, 0), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, text)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0, SEEN))    # nearly nothing: a click there still comes here
        for i in range(len(self.states)):
            self._sector(p, i)
        self._middle(p)
        self._dots(p)
        self._side(p)

    def picture(self):
        """The wheel (and the plate beside it) without the empty screen round them (the report, the preview)."""
        rect = self._circle(self.ring.outer + PAD)
        side = self.side()
        if side is not None:
            rect = rect.united(side)
        return self.grab(rect.toAlignedRect())
