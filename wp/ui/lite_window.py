"""The Lite mode on the screen (packages 75 D, 76 B, UI/DESIGN_SYSTEM.md 9; owner): plates over a VTT or a browser on the main
screen.

One frameless window that is always on top, the size of the free area of the main screen, see-through; its mask is exactly
the plates, so a click anywhere else goes to the program underneath. A plate = a block of wp/ui/lite_panels.py on a ground
of `opacity` percent (the lite profile; without it overlay_opacity of the theme).

A page (show_page) = the panels the profile gives it (wp/settings/lite.py). plates = {kind: Plate}: one widget of a kind for all
the pages, since one page is shown at a time. The bar with the pages stands on every page. Folded: only the pill.
Places: the lite profile ("plates": x, y, width, height; height 0 = by the content), else lite_places.flow over the widths of
layout_spec.json "lite". Only in the editor mode a plate has a head to drag it by, a cross to take it off the page and a corner to
resize it, sticks to the edge of the screen and is written to the profile (lite_place): outside it nothing moves."""
from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication, QPainter, QRegion
from PySide6.QtWidgets import QLabel, QPushButton, QWidget

from wp.app import lite_data as ld
from wp.app.lite_data import BAR, LIFE, MODE, PILL, QUICK
from wp.app.session import EDITOR_TOPICS, SETTINGS_TOPICS
from wp.i18n import names
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import lite_blocks as lb
from wp.ui import lite_panels
from wp.ui import look
from wp.ui.lite_places import Plate as Want
from wp.ui.lite_places import flow
from wp.ui import undo_keys

SPEC = lb.LITE
PERCENT = 100
ALL = "all"
PAGE = SPEC["page"]
PLACES = {p["id"]: p for p in SPEC["panels"]}
WIDTHS = dict(SPEC["widths"], **{k: p["w"] for k, p in PLACES.items()})
CORNER, CROSS = "\u25e2", "\u2715"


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

    def __init__(self, lite, kind, block):
        super().__init__(lite)
        self.lite, self.kind, self.block, self.start = lite, kind, block, None
        self.setObjectName("lite_plate")
        block.setParent(self)
        self.head, self.corner = Handle(self, Qt.SizeAllCursor), Handle(self, Qt.SizeFDiagCursor)
        self.head.moved.connect(lambda dx, dy: self.drag(dx, dy, 0, 0))
        self.corner.moved.connect(lambda dx, dy: self.drag(0, 0, dx, dy))
        self.corner.setText(CORNER)
        for h in (self.head, self.corner):
            h.dropped.connect(self.drop)
        self.cross = QPushButton(CROSS, self)              # takes the panel off this page (package 76)
        self.cross.setObjectName("lite_cross")
        self.cross.clicked.connect(self.remove)

    def remove(self):
        return self.lite.set_panels([k for k in self.lite.page()["panels"] if k != self.kind])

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
            _x, _y, _w, h = self.lite.places().get(self.lite.place_id(self.kind), (0, 0, 0, 0))
        return self.lite.win.session_settings("lite_place", plate=self.lite.place_id(self.kind), rect=[x, y, w, h])

    def show_at(self, rect):
        self.setGeometry(rect)
        on, top = self.lite.editing(), self.lite.head()
        self.head.setVisible(on)
        self.corner.setVisible(on)
        self.cross.setVisible(on and self.kind not in (BAR, PILL))
        self.block.setGeometry(0, top, rect.width(), rect.height() - top)
        if on:
            self.head.setGeometry(0, 0, rect.width(), top)
            self.corner.setGeometry(rect.width() - top, rect.height() - top, top, top)
            self.corner.raise_()
            self.cross.setGeometry(rect.width() - top, 0, top, top)
            self.cross.raise_()


class LiteWindow(QWidget):
    look = "panels"                    # wp/ui/lite_pick.py
    disposed = False

    def __init__(self, mode):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setObjectName("lite")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)     # the VTT keeps the keyboard
        self.mode, self.win, self.session = mode, mode.win, mode.win.session
        self.fixed = None                  # tests: the free area of the screen
        self.plates, self.placed, self.now, self.waiting, self.colors, self.scale = {}, {}, "", False, {}, 1.0
        self.session.subscribe(self.on_topics)
        self.undo_keys = undo_keys.bind(self, self.session)    # package 84 L3
        app = QGuiApplication.instance()
        app.primaryScreenChanged.connect(lambda _s: self.adapt_soon())
        app.primaryScreen().availableGeometryChanged.connect(lambda _g: self.adapt_soon())

    def begin(self):
        """Lite is shown (CornerLite puts its blocks in the place of those of the window)."""

    def end(self):
        self.hide()

    def dispose(self):
        """Another look came: this window is really gone, nothing of it listens any more."""
        self.disposed = True
        self.end()
        self.session.unsubscribe(self.on_topics)
        keeper, roll = getattr(self.win, "creatures", None), getattr(self.win, "roll20", None)
        if keeper is not None and keeper.lite_strip is not None and self.isAncestorOf(keeper.lite_strip):
            keeper.lite_strip = None
        if roll is not None:
            roll.marks = [b for b in roll.marks if not self.isAncestorOf(b)]
        self.deleteLater()

    def show_passing(self):
        """The clicks go through or come back."""

    # ------------------------------------------------------------ what is there
    @property
    def life(self):
        return self.plate(LIFE).block

    @property
    def bar(self):
        return self.plate(BAR).block

    def ready(self, kind):
        """The block of a kind, up to date also when it is not on the page of now (a key, a cell works through it)."""
        block = self.plate(kind).block
        if not block.isVisible():
            block.refresh(self.session)
        return block

    def profile(self):
        return self.session.profile(MODE)

    def pages(self):
        return ld.pages(self.session)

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
        if not self.editing():
            return 0
        return max(qss.load_shell()["min_target"], int(SPEC["row"] * self.scale))       # the cross stays 24 px at 80 %

    def shown(self):
        """The kinds of the plates of now: the bar and the quick access panel first, the others keep clear of them."""
        if self.mode.folded:
            return (PILL,)
        panels = [k for k in self.page()["panels"] if k in ld.KINDS]      # a newer version's panel is left out (A7)
        return (BAR,) + tuple(k for k in panels if k == QUICK) + tuple(k for k in panels if k != QUICK)

    def plate(self, kind):
        if kind not in self.plates:
            block = lite_panels.build(self, kind)
            self.plates[kind] = Plate(self, kind, block)
            if self.colors:
                self._dress(block)
        return self.plates[kind]

    def place_id(self, kind):
        return ld.place(self.page(), kind)

    def set_panels(self, panels):
        """The editor mode: what the page of now shows, in this order."""
        return self.win.session_settings("lite_panels", pid=self.page()["id"], panels=list(panels))

    # ------------------------------------------------------------ pages
    def show_page(self, pid):
        if pid not in [p["id"] for p in self.pages()]:
            return False
        self.now = pid
        self.refresh_all()
        return True

    def show_kind(self, kind):
        """Something asks for a panel of this kind; without a page that has it the message line says so."""
        page = ld.with_kind(self.session, kind, self.page()["id"])
        if page is None:
            self.say(self.win.tr("lite.no_page", name=ld.kind_name(self.win.tr, kind)), cp.WARNING)
            return False
        return self.show_page(page["id"])

    def press_cell(self, i):
        """The key of a cell of the quick access panel: the same press as a click; what only shows a number says it here."""
        panel = self.ready(QUICK).panel
        if i is None or i >= len(panel.data["layout"]) or not panel.data["layout"][i]:
            self.say(self.win.tr("keys.nothing"), cp.WARNING)
            return None
        panel.hint_text = ""
        r = panel.press(i)
        if panel.hint_text:
            self.say(panel.hint_text)
        return r

    # ------------------------------------------------------------ show
    def _dress(self, block):
        block.scale = self.scale
        block.set_gap(int(SPEC["pad"] * self.scale))
        block.apply_look(self.colors, self.scale, self.session)
        block.retranslate(self.win.tr)

    def apply_look(self):
        """The theme of the program in the sizes of Lite."""
        prof, theme = self.profile(), self.win.theme()
        theme = look.over_game(self.win, theme, prof.get("opacity"))
        self.scale = float(prof.get("scale", PERCENT)) / PERCENT
        self.colors = look.tokens(self.win, theme, scale=self.scale)
        shell = qss.load_shell()           # 80 % does not make a 9 px text (package 81)
        sizes = {k: int(max(shell["min_font_px"], SPEC[k] * self.scale)) for k in ("number", "hp", "caption")}
        sizes["button"] = int(SPEC["button"] * self.scale)
        style = look.style(self.win, theme, scale=self.scale) + qss.lite_qss(
            self.colors, prof.get("opacity") or theme["overlay_opacity"], sizes)
        if style != self.styleSheet():
            self.setStyleSheet(style)
        for p in self.plates.values():
            self._dress(p.block)
        self.refresh_all()

    def refresh_all(self):
        on = self.editing()
        cp.outdated(self.bar.message, self.win.session.character)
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
        if names.mid() != getattr(self, "named", self.win.named):      # package 86 N: other words for the same
            self.named = names.mid()
            self.apply_look()
            self.refresh_all()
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
        self.bar.show_undo(self.win.tr)
        self.place()

    # ------------------------------------------------------------ the places
    def area(self):
        return self.fixed or QGuiApplication.primaryScreen().availableGeometry()

    def adapt_soon(self):
        if not self.waiting and not self.disposed:
            self.waiting = True
            QTimer.singleShot(0, self, self._adapt_now)

    def _adapt_now(self):
        self.waiting = False
        if self.mode.on:
            self.place()

    def px(self, *numbers):
        return tuple(int(v * self.scale) for v in numbers)

    def high(self, pid, w):
        """By the content; a tab page has a height of its own and scrolls."""
        own = self.px(PAGE["h"])[0] if pid in ld.TABS else self.plate(pid).block.want_height(w)
        return own + self.head()

    def low(self, pid, w):
        return self.plate(pid).block.least_height(w) + self.head()

    def _flow(self, kinds, wide, tall):
        """The plates the player has not moved, in the order of the page (wp/ui/lite_places.py)."""
        if not kinds:                      # the pill alone
            return {}
        gap, left, least = self.px(SPEC["gap"], *PAGE["pos"])
        rows = []
        for kind in kinds:
            w = min(wide - left, max(self.px(WIDTHS.get(kind, PAGE["w"]))[0], self.plate(kind).block.least_width()))
            rows.append(Want(kind, w, self.high(kind, w), self.low(kind, w)))
        quick = self.placed.get(QUICK)
        keep = quick and (quick.left(), quick.top(), quick.right())
        got = flow(rows, wide, tall, left, max(least, self.placed[BAR].bottom() + gap), gap, keep)
        return {k: QRect(*r) for k, r in got.items()}

    def _default(self, kind, wide, tall):
        """The bar, the pill and the quick access panel: the place of layout_spec.json, the panel at the bottom."""
        spec = PLACES.get(kind) or SPEC[kind]
        gap, want, x, y = self.px(SPEC["gap"], spec["w"], *spec["pos"])
        w = min(wide - gap, max(self.plate(kind).block.wide(), want))
        h = self.high(kind, w)
        return QRect(min(x, wide - w), tall - h - gap if kind == QUICK else y, w, h)

    def kept(self, r, plate, sized=False):
        """The rectangle inside the screen; while it is dragged it sticks to a near edge."""
        wide, tall = self.area().width(), self.area().height()
        near = int(SPEC["snap"] * self.scale) if plate.start is not None else 0
        x, y = r.x(), r.y()
        w = min(max(r.width(), int(SPEC["least_w"] * self.scale)), wide)
        h = min(max(r.height(), self.low(plate.kind, w)), tall)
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
        shown, saved, moved, self.placed = self.shown(), self.places(), {}, {}
        self.bar.show_pages(self.win.tr, self.pages(), self.page()["id"])
        for kind in shown:
            x, y, w, h = saved.get(self.place_id(kind)) or (0, 0, 0, 0)
            if w:
                moved[kind] = QRect(x, y, w, h or self.high(kind, w))
        for kind in shown:
            if kind in ld.SHARED:
                self._stand(kind, moved.get(kind) or self._default(kind, wide, tall))
        free = self._flow([k for k in shown if k not in moved and k not in ld.SHARED], wide, tall)
        for kind in shown:
            if kind not in ld.SHARED:
                self._stand(kind, moved.get(kind) or free[kind])
        for kind, plate in self.plates.items():
            if kind not in shown:
                plate.hide()
        self.update_mask()

    def _stand(self, kind, rect):
        plate, tr = self.plate(kind), self.win.tr
        plate.head.setText(ld.kind_name(tr, kind))
        plate.cross.setToolTip(tr("lite.pages.take_off"))
        self.placed[kind] = self.kept(rect, plate)
        plate.show_at(self.placed[kind])
        plate.show()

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
        cp.outdated(self.bar.message, self.win.session.character)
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
