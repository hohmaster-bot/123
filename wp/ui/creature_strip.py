"""Switching to a companion (package 89A A0): the strip of small portraits beside the menu "Liv | Wolf | Alfa" (only when a
companion exists) and the page of the open one in place of the sheet. Creatures(win) is the one keeper of a main window: the
page, the windows of their own, the small windows of Lite; it listens to the Session and draws only what is on the screen.
The combat, the log and Roll20 stay common: on the page stand the round, "Zero initiative" and the log."""
from PySide6.QtCore import QObject, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QScrollArea, QStackedWidget, QVBoxLayout, QWidget

from wp.app import creature_view as cv
from wp.app.forms import character_name
from wp.app.session import SETTINGS_TOPICS
from wp.ui import auto_scale as asc
from wp.ui import components as cp
from wp.ui import creature_card as cc
from wp.ui import creature_windows as cw
from wp.ui import ns_creature
from wp.ui import ns_strip
from wp.ui import screen_pick as sp
from wp.ui import tube_logic as tl
from wp.ui.tube import color

PORTRAIT, LINE = 22, 4                 # px at 100 %: the picture and the HP line of a portrait
NAME_MOST = 14                         # letters of a name in the strip
DOTS = "\u2026"
ALL = "all"


def short(name):
    return name if len(name) <= NAME_MOST else name[:NAME_MOST - 1] + DOTS


def small_picture(session, block, name, size, colors):
    """The picture of a creature, or the letters of the name on a ground."""
    path = cv.picture(session, block) if block is not None else ""
    pix = QPixmap(path) if path else QPixmap()
    if not pix.isNull():
        return pix.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation).copy(0, 0, size, size)
    pix = QPixmap(size, size)
    pix.fill(QColor(color(colors.get("tube_empty"))))
    p = QPainter(pix)
    f = p.font()
    f.setPixelSize(max(12, size // 2))
    p.setFont(f)
    p.setPen(QColor("#ffffff"))
    p.drawText(pix.rect(), Qt.AlignCenter, cv.letters(name))
    p.end()
    return pix


class Portrait(QPushButton):
    """A name with its picture; along the bottom the thin line of the HP."""

    def __init__(self, strip, cid, name, hp, block=None):
        super().__init__(short(name))
        self.cid, self.hp, self.colors = cid, hp, strip.win.tokens
        size = strip.px(PORTRAIT)
        self.setObjectName("small")
        cp.kind(self, cp.SEGMENT)
        self.setCheckable(True)
        self.setIconSize(QSize(size, size))
        self.setIcon(QIcon(small_picture(strip.win.session, block, name, size, self.colors)))
        self.line = strip.px(LINE)
        self.setContextMenuPolicy(Qt.CustomContextMenu)

    def paintEvent(self, event):
        super().paintEvent(event)
        have, most = self.hp
        p = QPainter(self)
        r = self.rect().adjusted(self.line, self.height() - self.line - 1, -self.line, -1)
        p.fillRect(r, color(self.colors.get("tube_empty")))
        r.setWidth(int(r.width() * tl.fill(have, most)))
        p.fillRect(r, color(self.colors.get("hp")))
        p.end()


class Strip(QWidget):
    """The portraits; pick(cid) is what a press does ("" = the character)."""

    def __init__(self, keeper, pick, scale=None, parent=None):
        super().__init__(parent)
        self.keeper, self.win, self.pick, self.scale = keeper, keeper.win, pick, scale
        self.portraits = {}
        self.lay = QHBoxLayout(self)
        self.lay.setContentsMargins(0, 0, 0, 0)
        self.hide()

    def px(self, n):
        return int(n * (self.scale() if self.scale else asc.number(self.win.session)))

    def refresh(self, now):
        s, found = self.win.session, self.keeper.found()
        cp.drop_focus(self)
        while self.lay.count():
            w = self.lay.takeAt(0).widget()
            w.hide()
            w.setParent(None)
            w.deleteLater()
        self.portraits = {}
        self.setVisible(bool(found))
        if not found:
            return
        name = character_name(s)
        hp = s.view("resources")["hp"]
        if self.scale is None and sp.is_new(self.win):          # package 94 B.1: equal cells with "+" on the new main screen
            ns_strip.fill_strip(self, found, (name, (hp["current"], hp["max"])), now)
            return
        self._add(Portrait(self, "", name, (hp["current"], hp["max"])), name, now)
        for b in found:
            h = b["head"]
            self._add(Portrait(self, h["id"], h["name"], (h["hp"], h["hp_max"]), b), cv.line(self.win.tr, b), now)

    def wheelEvent(self, event):
        """The mouse wheel over the strip: the next one, the one before."""
        if self.scale is None and event.angleDelta().y():
            self.keeper.next(-1 if event.angleDelta().y() > 0 else 1)
            event.accept()

    def _add(self, p, tip, now):
        p.setChecked(p.cid == now)
        p.setToolTip(tip + ("\n" + self.win.tr("creature.strip_tip") if p.cid else ""))
        p.clicked.connect(lambda _=False, c=p.cid: self.pick(c))
        if p.cid:
            p.customContextMenuRequested.connect(lambda _pos, c=p.cid: self.keeper.apart(c))
        self.portraits[p.cid] = p
        self.lay.addWidget(p)
        p.show()                               # Qt shows it only later, and a hidden portrait has no width


class CreaturePage(QWidget):
    """The card in place of the sheet, over it the common things: the round, the zero initiative, the log."""

    def __init__(self, keeper):
        super().__init__()
        self.keeper, self.win = keeper, keeper.win
        lay = QVBoxLayout(self)
        top = QHBoxLayout()
        self.back = QPushButton()
        self.back.clicked.connect(lambda _=False: keeper.show_creature(""))
        self.round = QLabel()
        self.round.setObjectName("row_label")
        self.zero, self.start, self.log = QPushButton(), QPushButton(), QPushButton()
        cp.kind(self.zero, cp.PRIMARY)
        self.zero.clicked.connect(lambda _=False: keeper.host.run("tick"))
        self.start.clicked.connect(lambda _=False: keeper.host.run(
            "end_combat" if self.win.session.view("combat")["in_combat"] else "start_combat"))
        self.log.clicked.connect(lambda _=False: __import__("wp.ui.fight_log_window", fromlist=["x"]).open_log(self.win))
        for w in (self.back, self.round, self.start, self.zero, self.log):
            top.addWidget(w)
        top.addStretch(1)
        lay.addLayout(top)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        lay.addWidget(self.scroll, 1)
        self.card = None

    def show_card(self, cid):
        if self.card is None or self.card.cid != cid:
            self.card = cc.CreatureCard(self.keeper.host, cid, cc.LARGE)
            self.scroll.setWidget(self.card)
        else:
            self.card.refresh()
        tr, c = self.win.tr, self.win.session.view("combat")
        self.back.setText("\u2190 " + short(character_name(self.win.session)))
        self.back.setToolTip(tr("creature.back_tip"))
        self.round.setText(tr("fight.round", n=c["round"]) if c["in_combat"] else tr("creature.no_combat"))
        self.zero.setText(tr("combat.zero"))
        self.zero.setVisible(c["in_combat"])
        self.start.setText(tr("combat.end" if c["in_combat"] else "combat.start"))
        self.log.setText(tr("fight.title"))


class Creatures(QObject):
    def __init__(self, win):
        super().__init__(win)
        self.win, self.now, self.windows, self.lite, self.page = win, "", {}, {}, None
        self.host = cw.Host(win)
        self.stack = QStackedWidget()
        self.stack.addWidget(win.scroll)
        win.setCentralWidget(self.stack)
        self.strip = Strip(self, self.show_creature, None, win)
        self.lite_strip = None

    def join(self):
        """After the menu and the mark of Roll20: the strip shares their corner; the Session is heard."""
        bar = self.win.menuBar()
        old = bar.cornerWidget()
        box = QWidget()
        box.setObjectName("list_inner")
        row = QHBoxLayout(box)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.strip)
        if old is not None:
            row.addWidget(old)
        self.corner = box
        bar.setCornerWidget(box)
        self.win.session.subscribe(self.on_topics)

    def found(self):
        """Who stands in the strip: the companions; on the new main screen and in the new Lite every creature that is on (packages 94 B.1, 96)."""
        if self.win.lite_mode.lite.look != "panels" if self.lite_on() else sp.is_new(self.win):
            return cv.on_field(self.win.session)
        return cv.companions(self.win.session)

    # ------------------------------------------------------------ what is shown
    def on_topics(self, topics):
        if self.win.gone:
            return
        if tuple(topics) == SETTINGS_TOPICS and self.lite_on():
            for w in self.lite.values():
                w.dress()
        self.refresh()

    def lite_on(self):
        mode = self.win.lite_mode
        return mode is not None and mode.on

    def refresh(self):
        """Everything of the creatures that is on the screen."""
        have = {b["head"]["id"] for b in cv.cards(self.win.session)}
        if self.now and self.now not in {b["head"]["id"] for b in self.found()}:
            self.now = ""
        for w in list(self.windows.values()):
            w.refresh()
        for cid in [c for c in self.lite if c not in have]:
            self.close_lite(cid)
        if self.lite_on():
            for w in self.lite.values():
                w.refresh()
            if self.lite_strip is not None:
                self.lite_strip.refresh("")
                self._mark_lite()
            return
        self.strip.refresh(self.now)
        self.measure()
        QTimer.singleShot(0, self.win, self.measure)     # once more when the window is laid out
        if self.now:
            self.page.show_card(self.now)
        self.stack.setCurrentIndex(1 if self.now else 0)

    def measure(self):
        """The corner of the menu takes the width of the portraits of now."""
        if self.win.gone:
            return
        high = 0
        if sp.is_new(self.win) and not self.lite_on():       # 28 px and the air around them, with creatures or without
            s = asc.number(self.win.session)
            high = round((ns_strip.SPEC["px"]["creature_h"] + 8) * s)
            self.corner.layout().setContentsMargins(0, round(4 * s), round(8 * s), round(3 * s))
        else:
            self.corner.layout().setContentsMargins(0, 0, 0, 0)
        self.corner.setMinimumHeight(high)
        self.corner.layout().activate()
        self.corner.adjustSize()
        self.win.menuBar().setCornerWidget(self.corner)
        self.corner.setVisible(True)

    def fit(self):
        """The window has another width: as many cells as fit now (the new main screen)."""
        if self.found() and getattr(self.strip, "fitted", None) not in (None, ns_strip.room(self.strip)):
            self.strip.refresh(self.now)
            self.measure()

    def show_creature(self, cid):
        """The card of a companion in place of the sheet; "" = the character again."""
        kind = ns_creature.NewPage if sp.is_new(self.win) else CreaturePage
        if cid and type(self.page) is not kind:
            if self.page is not None:
                self.stack.removeWidget(self.page)
                self.page.deleteLater()
            self.page = kind(self)
            self.stack.addWidget(self.page)
        self.now = cid
        self.refresh()
        return self.now

    def leave(self):
        """Esc on the page of a creature: back to the fight; False = no page was open."""
        if not self.now:
            return False
        self.show_creature("")
        return True

    def next(self, step=1):
        """The key "next companion": the character, the first companion ... and again."""
        ring = [""] + [b["head"]["id"] for b in self.found()]
        return self.show_creature(ring[(ring.index(self.now) + step) % len(ring)] if self.now in ring else "")

    def apart(self, cid):
        """The card in a window of its own (one per creature); in Lite the small one."""
        if self.lite_on():
            return self.toggle_lite(cid)
        box = self.windows.get(cid)
        if box is None:
            box = self.windows[cid] = cw.CreatureWindow(self.win, cid)
            if not self.win.quiet:
                box.show()
                cw.put(box, cw.kept_place(self.win, box.key), cw.STEP * (len(self.windows) - 1))
        elif not self.win.quiet:
            box.raise_()
            box.activateWindow()
        return box

    # ------------------------------------------------------------ Lite
    def strip_for_lite(self, lite, bar):
        """The same portraits in the bar of Lite: a press opens or closes the small window."""
        self.lite_strip = Strip(self, self.toggle_lite, lambda: lite.scale, bar)
        self.lite_strip.refresh("")
        return self.lite_strip

    def _mark_lite(self):
        for cid, p in (self.lite_strip.portraits if self.lite_strip is not None else {}).items():
            p.setChecked(cid in self.lite)

    def toggle_lite(self, cid):
        if not cid:                            # the character: every small window goes
            for c in list(self.lite):
                self.close_lite(c)
        elif cid in self.lite:
            self.close_lite(cid)
        else:
            box = self.lite[cid] = cw.LiteCreature(self.win, cid)
            cw.put(box, cw.kept_place(self.win, box.key), cw.STEP * (len(self.lite) - 1))
            if not self.win.quiet:
                box.show()
        self._mark_lite()
        return self.lite.get(cid)

    def close_lite(self, cid):
        box = self.lite.pop(cid, None)
        if box is not None:
            box.hide()
            box.deleteLater()
        self._mark_lite()

    def sync_lite(self):
        """Lite came, went, folded: its small windows with it."""
        mode = self.win.lite_mode
        shown = mode.on and not mode.folded and not self.win.quiet
        for w in self.lite.values():
            w.setVisible(shown)
        if not mode.on:
            self.refresh()


def open_creature(win, cid):
    return win.creatures.apart(cid)
