"""The radial menu on the screen (package 79 C; UI/DESIGN_SYSTEM.md 10.5, the owner's "круговое меню"): plates in a circle
round the mouse, one line of live numbers on each, the lit one in full in the middle. It takes no keyboard: the program under
it keeps typing. Where the plates stand: wp/app/radial.py; what they hold: wp/app/radial_data.py; a choice goes the way a cell
of the quick panel goes (wp/ui/quick_run.py): one press for both. Opening, pointing and cancelling change nothing.

open_menu(win, mid) -> the menu, or None (no such menu, nothing in it, a question of the program is open). The menu is a window
over the whole screen of the cursor, invisible round the plates: the direction of the mouse chooses, a click beyond the menu
and the right button cancel, the wheel turns to the next circle. Esc is asked of Windows while the menu is open."""
import math
import re

from PySide6.QtCore import QEvent, QObject, QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QCursor, QFont, QFontMetrics, QGuiApplication, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QDialog, QWidget

from wp.app import lite_data as ld
from wp.app import quick_cells as qc
from wp.app import quick_more as qm
from wp.app import radial as geo
from wp.app import radial_data as rm
from wp.ui import attack_list
from wp.ui import components as cp
from wp.ui import lite_mode, look, quick_run
from wp.ui import overlay_win as ow
from wp.ui import slot_icons as si
from wp.ui import tab_logic as tl
from wp.ui.quick_block import QuickBlock

NL = "\n"
MOVED = 4                              # px of the mouse before a direction counts (a menu moved off an edge lights nothing)
PIC = 36                               # px at 100 %: the picture of a plate
PAD, DOT, SEEN = 6, 7, 1               # the air inside a plate, a page dot, the alpha of the screen round the plates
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
    items = rm.items(session, tr, m, lite=mode.on)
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
    half = geo.layout(len(menu.circles[0]), menu.scale).half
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
        """The circle `page`: its plates, their numbers, where they stand (again on the screen of the cursor)."""
        session, tr = self.win.session, self.win.tr
        lang = session.setting("language")
        self.page = page % len(self.circles)
        cells = self.circles[self.page]
        self.states = tuple(qc.state(session, tr, lang, c) for c in cells)
        self.lives = tuple(rm.live(session, tr, c, st) for c, st in zip(cells, self.states))
        ring = geo.layout(len(cells), self.scale)
        fit = min(1.0, self.area.width() / (2 * ring.half[0]), self.area.height() / (2 * ring.half[1]))
        if fit < 1.0:                  # a large interface scale on a small screen
            ring = geo.layout(len(cells), self.scale * fit)
        self.ring = ring
        if not self.moved:
            x, y = geo.place((self.start.x(), self.start.y()), ring.half,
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
        """The plate of the item i (of this window)."""
        w, h = self.ring.plate
        x, y = self.ring.centres[i]
        return QRectF(self.centre.x() + x - w / 2, self.centre.y() + y - h / 2, w, h)

    def middle(self):
        w, h = self.ring.middle
        return QRectF(self.centre.x() - w / 2, self.centre.y() - h / 2, w, h)

    def detail(self):
        """(title, column, second column) of the middle: the lit item in full, or what to do."""
        tr, i = self.win.tr, self.lit_index
        if i is None:
            return rm.menu_name(tr, self.menu_record), tr("radial.hint"), ""
        cell, st = self.circles[self.page][i], self.states[i]
        kind = tr("quick.kind." + cell["kind"])
        if cell["kind"] == qc.ATTACK:
            r = next((r for r in qm.attacks(self.win.session) if r["id"] == cell["id"]), None)
            if r is not None:
                return (st.name, attack_list.hit_tip(tr, r) + NL + attack_list.crit_text(tr, r),
                        attack_list.damage_text(tr, r) + NL + attack_list.damage_tip(tr, r))
        lines = [kind, self.lives[i], st.why if st.why != self.lives[i] else "", st.text[:TEXT_MAX]]
        return st.name, NL.join(x for x in lines if x), ""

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

    def _box(self, p, rect, fill, edge):
        radius = float(self.colors.get("radius", 4))
        p.setBrush(self._color(fill, self.alpha))
        p.setPen(QPen(self._color(edge), 1))
        p.drawRoundedRect(rect, radius, radius)

    def _picture(self, p, box, st, ink):
        side = int(box.width())
        if st.picture:
            pm = QPixmap(st.picture)
            if not pm.isNull():
                pm = pm.scaled(box.size().toSize(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                return p.drawPixmap(box.topLeft().toPoint(), pm)
        if st.icon:
            return p.drawPixmap(box.topLeft().toPoint(), si.path_pixmap(st.icon, ink.name(), side))
        if st.slot:
            return p.drawPixmap(box.topLeft().toPoint(), si.pixmap(st.slot, ink.name(), side))
        p.setPen(QPen(ink, 1))           # no picture: one or two letters in a circle (DESIGN_SYSTEM 10.6)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(box.adjusted(1, 1, -1, -1))
        p.setFont(self._font("body", True))
        return p.drawText(box, Qt.AlignCenter, letters(st.name))

    def _line(self, p, rect, text, font, color):
        p.setFont(font)
        p.setPen(color)
        p.drawText(rect, Qt.AlignLeft | Qt.AlignVCenter,
                   QFontMetrics(font).elidedText(text, Qt.ElideRight, int(rect.width())))

    def _plate(self, p, i):
        st, rect, lit = self.states[i], self.plate(i), i == self.lit_index
        self._box(p, rect, "accent" if lit else "surface", "accent" if lit else "border")
        ink = self._color("accent_text" if lit else "muted" if st.dim else "text")
        side, pad = PIC * self.ring.plate[0] / geo.PLATE_W, PAD
        box = QRectF(rect.x() + pad, rect.center().y() - side / 2, side, side)
        self._picture(p, box, st, ink)
        x = box.right() + pad
        width, half = rect.right() - pad - x, rect.height() / 2
        if not self.lives[i]:          # no live line: a long name takes two lines
            p.setFont(self._font("body", True))
            p.setPen(ink)
            return p.drawText(QRectF(x, rect.y(), width, rect.height()), Qt.AlignLeft | Qt.AlignVCenter | Qt.TextWordWrap,
                              st.name)
        self._line(p, QRectF(x, rect.y() + 2, width, half), st.name, self._font("body", True), ink)
        quiet = self._color("accent_text" if lit else "warning" if st.dim else "muted")
        self._line(p, QRectF(x, rect.y() + half - 2, width, half), self.lives[i], self._font("caption"), quiet)

    def _middle(self, p):
        title, left, right = self.detail()
        rect = self.middle()
        self._box(p, rect, "surface", "border")
        inner = rect.adjusted(PAD, PAD, -PAD, -PAD)
        head = QFontMetrics(self._font("label", True)).height()
        self._line(p, QRectF(inner.x(), inner.y(), inner.width(), head), title, self._font("label", True),
                   self._color("text"))
        body = inner.adjusted(0, head + PAD, 0, 0)
        p.setFont(self._font("caption"))
        p.setPen(self._color("text" if self.lit_index is not None else "muted"))
        flags = Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap
        if right:
            half = (body.width() - PAD) / 2
            p.drawText(QRectF(body.x(), body.y(), half, body.height()), flags, left)
            p.drawText(QRectF(body.x() + half + PAD, body.y(), half, body.height()), flags, right)
        else:
            p.drawText(body, flags, left)
        for n in range(len(self.circles) if len(self.circles) > 1 else 0):
            x = rect.center().x() + (n - (len(self.circles) - 1) / 2) * (DOT * 2)
            p.setPen(Qt.NoPen)
            p.setBrush(self._color("accent" if n == self.page else "border"))
            p.drawEllipse(QPointF(x, rect.bottom() - PAD), DOT / 2, DOT / 2)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(0, 0, 0, SEEN))    # nearly nothing: a click there still comes here
        for i in range(len(self.states)):
            self._plate(p, i)
        self._middle(p)

    def picture(self):
        """The menu without the empty screen round it (the pictures of the report, the preview of the settings)."""
        w, h = self.ring.half
        rect = QRectF(self.centre.x() - w - PAD, self.centre.y() - h - PAD, 2 * (w + PAD), 2 * (h + PAD)).toRect()
        return self.grab(rect)
