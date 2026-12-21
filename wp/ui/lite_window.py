"""The Lite mode on the screen (package 75 D, UI/DESIGN_SYSTEM.md 9; owner): plates over a VTT or a browser on the main screen.

One frameless window that is always on top, the size of the free area of the main screen, see-through; its mask is exactly
the plates, so a click anywhere else goes to the program underneath. A plate = a block of wp/ui/lite_blocks.py on a ground
of `opacity` percent (the lite profile; without it overlay_opacity of the theme).

Pages (show_page): "combat" = the plates life, fight, statuses; every other kind = one plate with that tab page. The bar with
the pages stands on every page, the quick access panel too, at the bottom. Folded: only the pill.
Places: the lite profile ("plates": x, y, width, height; height 0 = by the content), else layout_spec.json "lite". Only in the
editor mode a plate has a head to drag it by and a corner to resize it, sticks to the edge of the screen and is written to the
profile (lite_place): outside it nothing moves."""
from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication, QPainter, QRegion
from PySide6.QtWidgets import QLabel, QWidget

from wp.app.session import EDITOR_TOPICS, SETTINGS_TOPICS
from wp.app.lite_data import COMBAT, MODE
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import lite_blocks as lb
from wp.ui import look

SPEC = lb.LITE
PERCENT = 100
ALL = "all"
LIFE, FIGHT, STATUSES, QUICK, BAR, PILL, PAGE = "life", "fight", "statuses", "quick", "bar", "pill", "page"
CLASSES = {LIFE: (lb.LifeBlock, lb.RESOURCES), FIGHT: (lb.FightBlock, "combat"), STATUSES: (lb.StatusBlock, "statuses"),
           QUICK: (lb.QuickLite, lb.QUICK), BAR: (lb.BarBlock, lb.TABS), PILL: (lb.PillBlock, lb.RESOURCES)}
COLUMN = (LIFE, FIGHT, STATUSES)
SHRINK = (LIFE, STATUSES)              # what gets lower (and scrolls) when the column is higher than the screen
FIRST = (BAR, QUICK)                   # placed first: the others keep clear of them
PLACES = {p["id"]: p for p in SPEC["panels"]}
CORNER = "\u25e2"


class Handle(QLabel):
    """The head (moves the plate) and the corner (its size), the editor mode only."""
    moved, dropped = Signal(int, int), Signal()

    def __init__(self, parent, cursor):
        super().__init__(parent)
        self.setObjectName("lite_handle")
        self.setAlignment(Qt.AlignCenter)
        self.setCursor(cursor)
        self.at = None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.at = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.at is not None:
            d = event.globalPosition().toPoint() - self.at
            self.moved.emit(d.x(), d.y())

    def mouseReleaseEvent(self, event):
        if self.at is not None:
            self.at = None
            self.dropped.emit()


class Plate(QWidget):
    """A block, over it (the editor mode) the head and the corner."""

    def __init__(self, lite, pid, block):
        super().__init__(lite)
        self.lite, self.pid, self.block, self.start = lite, pid, block, None
        self.setObjectName("lite_plate")
        block.setParent(self)
        self.head, self.corner = Handle(self, Qt.SizeAllCursor), Handle(self, Qt.SizeFDiagCursor)
        self.head.moved.connect(lambda dx, dy: self.drag(dx, dy, 0, 0))
        self.corner.moved.connect(lambda dx, dy: self.drag(0, 0, dx, dy))
        self.corner.setText(CORNER)
        for h in (self.head, self.corner):
            h.dropped.connect(self.drop)

    def drag(self, dx, dy, dw, dh):
        """The editor mode: the plate follows the mouse; let go = the profile."""
        if not self.lite.editing():
            return None
        if self.start is None:
            self.start = self.geometry()
        s = self.start
        self.show_at(self.lite.kept(QRect(s.x() + dx, s.y() + dy, s.width() + dw, s.height() + dh), self, bool(dw or dh)))
        self.lite.update_mask()
        return self.geometry()

    def drop(self):
        if self.start is None:
            return None
        sized, self.start = self.size() != self.start.size(), None
        x, y, w, h = self.geometry().getRect()
        if not sized:                      # only moved: the height still follows the content
            _x, _y, _w, h = self.lite.places().get(self.pid, (0, 0, 0, 0))
        return self.lite.win.session_settings("lite_place", plate=self.pid, rect=[x, y, w, h])

    def show_at(self, rect):
        self.setGeometry(rect)
        on, top = self.lite.editing(), self.lite.head()
        self.head.setVisible(on)
        self.corner.setVisible(on)
        self.block.setGeometry(0, top, rect.width(), rect.height() - top)
        if on:
            self.head.setGeometry(0, 0, rect.width(), top)
            self.corner.setGeometry(rect.width() - top, rect.height() - top, top, top)
            self.corner.raise_()


class LiteWindow(QWidget):
    def __init__(self, mode):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setObjectName("lite")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)     # the VTT keeps the keyboard
        self.mode, self.win, self.session = mode, mode.win, mode.win.session
        self.fixed = None                  # tests: the free area of the screen
        self.plates, self.placed, self.now, self.waiting, self.colors, self.scale = {}, {}, "", False, {}, 1.0
        for pid, (cls, panel) in CLASSES.items():
            self.plates[pid] = Plate(self, pid, lb.make(cls, self, panel))
        self.session.subscribe(self.on_topics)
        app = QGuiApplication.instance()
        app.primaryScreenChanged.connect(lambda _s: self.adapt_soon())
        app.primaryScreen().availableGeometryChanged.connect(lambda _g: self.adapt_soon())

    # ------------------------------------------------------------ what is there
    @property
    def life(self):
        return self.plates[LIFE].block

    @property
    def bar(self):
        return self.plates[BAR].block

    def profile(self):
        return self.session.profile(MODE)

    def pages(self):
        return tuple(self.profile()["pages"])

    def places(self):
        return self.profile().get("plates", {})

    def page(self):
        """The page shown now; a removed one gives way to the first."""
        pages = self.pages()
        return next((p for p in pages if p["id"] == self.now), pages[0])

    def editing(self):
        return bool(self.session.editor_mode)

    def head(self):
        """The height of the head of a plate: the editor mode only."""
        return int(SPEC["row"] * self.scale) if self.editing() else 0

    def shown(self):
        """The ids of the plates of now."""
        if self.mode.folded:
            return (PILL,)
        p = self.page()
        return FIRST + (COLUMN if p["kind"] == COMBAT else (PAGE + ":" + p["id"],))

    def plate(self, pid):
        if pid not in self.plates:
            kind = next(p["kind"] for p in self.pages() if PAGE + ":" + p["id"] == pid)
            block = lb.make(lb.PageBlock, self, lb.TABS).build(kind)
            self.plates[pid] = Plate(self, pid, block)
            self._dress(block)
        return self.plates[pid]

    def _forget_pages(self):
        """A page removed or showing another kind now: its plate goes."""
        kinds = {PAGE + ":" + p["id"]: p["kind"] for p in self.pages()}
        for pid in [k for k, v in self.plates.items() if k.startswith(PAGE) and kinds.get(k) != v.block.kind]:
            old = self.plates.pop(pid)
            old.hide()
            old.deleteLater()

    # ------------------------------------------------------------ pages
    def show_page(self, pid):
        if pid not in [p["id"] for p in self.pages()]:
            return False
        self.now = pid
        self.refresh_all()
        return True

    def show_kind(self, kind):
        """Something asks for a page of this kind; without such a page the message line says so."""
        pid = next((p["id"] for p in self.pages() if p["kind"] == kind), None)
        if pid is None:
            self.say(self.win.tr("lite.no_page", name=self.win.tr("tab." + kind)), cp.WARNING)
            return False
        return self.show_page(pid)

    # ------------------------------------------------------------ show
    def _dress(self, block):
        block.scale = self.scale
        block.set_gap(int(SPEC["pad"] * self.scale))
        block.apply_look(self.colors, self.scale, self.session)
        block.retranslate(self.win.tr)

    def apply_look(self):
        """The theme of the program in the sizes of Lite."""
        prof, theme = self.profile(), self.win.theme()
        self.scale = float(prof.get("scale", PERCENT)) / PERCENT
        self.colors = look.tokens(self.win, theme, scale=self.scale)
        sizes = {k: int(SPEC[k] * self.scale) for k in ("number", "hp", "caption", "button")}
        style = look.style(self.win, theme, scale=self.scale) + qss.lite_qss(
            self.colors, prof.get("opacity") or theme["overlay_opacity"], sizes)
        if style != self.styleSheet():
            self.setStyleSheet(style)
        self._forget_pages()
        for p in self.plates.values():
            self._dress(p.block)
        self.refresh_all()

    def refresh_all(self):
        on = self.editing()
        for pid in self.shown():
            b = self.plate(pid).block
            if b.property("editing") != on:
                b.setProperty("editing", on)
                cp.repolish(b)
            b.refresh(self.session)
        self.place()

    def on_topics(self, topics):
        if not self.mode.on or self.win.gone:
            return
        if tuple(topics) == SETTINGS_TOPICS:
            self.apply_look()
            self.mode.sync()
            return
        if tuple(topics) == EDITOR_TOPICS:
            self.refresh_all()
            self.mode.sync()
            return
        for pid in self.shown():
            b = self.plate(pid).block
            if ALL in topics or set(b.reads) & set(topics):
                b.refresh(self.session)
        self.place()

    # ------------------------------------------------------------ the places
    def area(self):
        return self.fixed or QGuiApplication.primaryScreen().availableGeometry()

    def adapt_soon(self):
        if not self.waiting:
            self.waiting = True
            QTimer.singleShot(0, self._adapt_now)

    def _adapt_now(self):
        self.waiting = False
        if self.mode.on:
            self.place()

    def px(self, *numbers):
        return tuple(int(v * self.scale) for v in numbers)

    def high(self, pid, w):
        return self.plate(pid).block.want_height(w) + self.head()

    def low(self, pid, w):
        return self.plate(pid).block.least_height(w) + self.head()

    def _column(self, wide, tall):
        """The fight page: the plates one under another; when the screen is too low for that, the fight and the statuses
        stand beside the life; what is still too high (the life, the statuses) gets lower and scrolls."""
        want, gap = self.px(PLACES[LIFE]["w"], SPEC["gap"])
        w = min(wide, max(want, self.plate(LIFE).block.least_width()))
        hs = {p: self.high(p, w) for p in COLUMN}
        x, top = self.px(*PLACES[LIFE]["pos"])
        top = max(top, self.placed[BAR].bottom() + gap)
        one = top + sum(hs.values()) + gap * len(COLUMN) <= tall or x + w + gap + w > wide
        out = {}
        for group in (COLUMN,) if one else (COLUMN[:1], COLUMN[1:]):
            quick, y = self.placed[QUICK], top
            room = min(tall, quick.top()) if x + w >= quick.left() else tall
            over = y + sum(hs[p] + gap for p in group) - room
            for p in [p for p in SHRINK if p in group]:
                cut = max(0, min(over, hs[p] - self.low(p, w)))
                hs[p], over = hs[p] - cut, over - cut
            for p in group:
                out[p] = QRect(x, y, w, hs[p])
                y += hs[p] + gap
            x += w + gap
        return out

    def _default(self, pid, wide, tall):
        """The place of layout_spec.json; the quick panel at the bottom, a page between the bar and the panel."""
        block, spec = self.plate(pid).block, PLACES.get(pid) or SPEC[PAGE if pid.startswith(PAGE) else pid]
        x, y = self.px(*spec["pos"])
        gap, want = self.px(SPEC["gap"], spec["w"])
        if pid.startswith(PAGE):
            w = min(wide - x, max(want, block.least_width()))
            y = max(y, self.placed[BAR].bottom() + gap)
            return QRect(x, y, w, min(*self.px(spec["h"]), self.placed[QUICK].top() - gap - y))
        w = min(wide - gap, max(block.wide(), want))
        h = self.high(pid, w)
        return QRect(min(x, wide - w), tall - h - gap if pid == QUICK else y, w, h)

    def kept(self, r, plate, sized=False):
        """The rectangle inside the screen; while it is dragged it sticks to a near edge."""
        wide, tall = self.area().width(), self.area().height()
        near = int(SPEC["snap"] * self.scale) if plate.start is not None else 0
        x, y = r.x(), r.y()
        w = min(max(r.width(), int(SPEC["least_w"] * self.scale)), wide)
        h = min(max(r.height(), self.low(plate.pid, w)), tall)
        if sized:
            return QRect(x, y, wide - x if wide - x - w <= near else w, tall - y if tall - y - h <= near else h)
        x, y = max(0, min(x, wide - w)), max(0, min(y, tall - h))
        x = 0 if x <= near else wide - w if wide - w - x <= near else x
        y = 0 if y <= near else tall - h if tall - h - y <= near else y
        return QRect(x, y, w, h)

    def place(self):
        """Every plate of now where the profile (or the spec) puts it, inside the screen."""
        area = self.area()
        if self.geometry() != area:
            self.setGeometry(area)
        wide, tall = area.width(), area.height()
        shown, saved, column, self.placed = self.shown(), self.places(), None, {}
        self.bar.show_pages(self.win.tr, self.pages(), self.page()["id"])
        for pid in shown:
            plate = self.plate(pid)
            if pid in saved:
                x, y, w, h = saved[pid]
                r = QRect(x, y, w, h or self.high(pid, w))
            elif pid in COLUMN:
                column = column or self._column(wide, tall)
                r = column[pid]
            else:
                r = self._default(pid, wide, tall)
            plate.head.setText(self.title(pid))
            self.placed[pid] = self.kept(r, plate)
            plate.show_at(self.placed[pid])
            plate.show()
        for pid, plate in self.plates.items():
            if pid not in shown:
                plate.hide()
        self.update_mask()

    def title(self, pid):
        tr = self.win.tr
        if pid.startswith(PAGE):
            return tr("tab." + self.plates[pid].block.kind)
        return tr("lite.bar" if pid == BAR else "layout.lite." + pid)

    def update_mask(self):
        """The window exists only where a plate stands: everything else is the program underneath."""
        region = QRegion()
        for pid in self.shown():
            region += QRegion(self.plates[pid].geometry())
        self.setMask(region)

    # ------------------------------------------------------------ messages
    def say(self, text, state=""):
        cp.say(self.bar.message, text, state)
        self.bar.message.setVisible(bool(text))
        self.bar.changed()

    def show_result(self, r):
        from wp.ui.page_window import result_text
        self.say(result_text(self.win, r), cp.WARNING if r.ok else cp.ERROR)
        return r

    def paintEvent(self, event):
        """Nothing under the plates."""
        p = QPainter(self)
        p.setCompositionMode(QPainter.CompositionMode_Clear)
        p.fillRect(event.rect(), Qt.black)
        p.end()

    def closeEvent(self, event):
        """Alt+F4 on Lite: back to the full window, nothing is lost."""
        if self.mode.on and not self.win.gone:
            event.ignore()
            QTimer.singleShot(0, self.mode.leave)
            return
        super().closeEvent(event)
