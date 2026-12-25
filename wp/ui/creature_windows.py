"""The windows of the creatures (package 89A A1, A3): the card in a window of its own (several may be open; place and size are
kept by the name of the creature), and the small one of Lite over the game: the picture, the name and the HP on the left, three
tabs on the right. Both hold the one card (wp/ui/creature_card.py)."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget

from wp.app import creature_view as cv
from wp.app import lite_data
from wp.app.session import SETTINGS_TOPICS
from wp.theme import qss
from wp.ui import components as cp
from wp.ui import creature_card as cc
from wp.ui.dialog_size import SizedDialog

PLACES = "window_places"
LITE_W = 420                           # px at 100 %
STEP = 32                              # a new window stands a little beside the last one
CROSS = "\u2715"


class Host:
    """Who runs the commands of a card: the messages go where the player looks."""

    def __init__(self, win):
        self.win = win

    def run(self, command, **params):
        win = self.win
        r = win.session.dispatch(command, **params)
        mode = win.lite_mode
        if mode is not None and mode.on:
            mode.lite.show_result(r)
        elif not r.ok:
            win.refusal(r)
        else:
            from wp.ui.page_window import result_text
            text = result_text(win, r)
            if text:
                win.status(text)
        return r


def kept_place(win, key):
    return dict(win.session.setting(PLACES) or {}).get(key)


def keep_place(win, key, widget):
    places = dict(win.session.setting(PLACES) or {})
    now = [widget.x(), widget.y()]
    if places.get(key) != now:
        win.set_setting(PLACES, dict(places, **{key: now}))


def put(widget, place, shift=0):
    """At its place, never outside the screen."""
    area = widget.screen().availableGeometry()
    x, y = place if place else (area.center().x() - widget.width() // 2 + shift, area.center().y() - widget.height() // 2 + shift)
    widget.move(max(area.left(), min(int(x), area.right() - widget.width())),
                max(area.top(), min(int(y), area.bottom() - widget.height())))


class CreatureWindow(SizedDialog, QDialog):
    LEAST = (420, 480)

    def __init__(self, win, cid):
        super().__init__(win)
        self.win, self.cid = win, cid
        name = cv.card(win.session, cid)["head"]["name"]
        self.key = cv.PLACE + name
        lay = QVBoxLayout(self)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.card = cc.CreatureCard(Host(win), cid)
        self.scroll.setWidget(self.card)
        lay.addWidget(self.scroll)
        self.setWindowTitle(name)
        self.setup_size(win, self.key)

    def refresh(self):
        b = cv.card(self.win.session, self.cid)
        if b is None:
            self.done(0)
            return
        self.setWindowTitle(b["head"]["name"])
        self.card.refresh()

    def done(self, result):
        keep_place(self.win, self.key, self)
        super().done(result)
        self.win.creatures.windows.pop(self.cid, None)
        self.deleteLater()


class LiteCreature(QWidget):
    """Over the game like Lite; dragged by its head."""

    def __init__(self, win, cid):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.win, self.cid, self.at = win, cid, None
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setObjectName("lite_creature")
        self.key = cv.PLACE_LITE + cv.card(win.session, cid)["head"]["name"]
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        top = QHBoxLayout()
        self.head = QLabel(cv.card(win.session, cid)["head"]["name"])
        self.head.setObjectName("lite_handle")
        self.head.setAlignment(Qt.AlignCenter)
        self.head.setCursor(Qt.SizeAllCursor)
        self.head.setMinimumHeight(int(qss.load_shell()["min_target"]))
        self.head.setToolTip(win.tr("creature.drag_tip"))
        self.head.mousePressEvent = self._press
        self.head.mouseMoveEvent = self._drag
        self.head.mouseReleaseEvent = self._drop
        self.cross = QPushButton(CROSS)
        self.cross.setObjectName("lite_cross")
        self.cross.setToolTip(win.tr("creature.close"))
        self.cross.clicked.connect(lambda _=False: win.creatures.close_lite(cid))
        top.addWidget(self.head, 1)
        top.addWidget(self.cross)
        lay.addLayout(top)
        self.card = cc.CreatureCard(Host(win), cid, cc.SMALL)
        lay.addWidget(self.card)
        self.dress()

    def dress(self):
        lite = self.win.lite_mode.lite
        self.setStyleSheet(lite.styleSheet())
        self.setFixedWidth(int(LITE_W * lite.scale))
        self.refresh()

    def refresh(self):
        b = cv.card(self.win.session, self.cid)
        if b is None:
            return False
        self.head.setText(b["head"]["name"])
        self.card.refresh()
        self.adjustSize()
        return True

    def _press(self, event):
        if event.button() == Qt.LeftButton:
            self.at = event.globalPosition().toPoint() - self.pos()

    def _drag(self, event):
        if self.at is not None:
            put(self, (event.globalPosition().toPoint() - self.at).toTuple())

    def _drop(self, _event):
        if self.at is not None:
            self.at = None
            keep_place(self.win, self.key, self)
