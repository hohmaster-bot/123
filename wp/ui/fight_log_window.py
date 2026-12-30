"""The window "Combat log" (package 84 L2): the lines of this fight, newest on top, a line between the rounds. A press on
a row opens under it what will come back and the button "Cancel" (a cancelled row: "Put back"); the right button (or
the Menu key) offers "Roll everything back to here". Non-blocking, keeps its place and size, Esc closes. Keyboard: the
arrows walk the rows, Enter opens one. The words are wp/app/fight_text.py, the doing is the Session."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QMenu, QPushButton, QScrollArea, QVBoxLayout, QWidget

from wp.app import fight_text as ft
from wp.app import number_cards as nc
from wp.app import strikes as st
from wp.i18n import i18n
from wp.ui.skins.sheet import Sheet
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import popups
from wp.ui import roll_copy as rc
from wp.ui.dialog_size import SizedDialog

PLACE, KEY = "window_places", "fight_log"
LEAST_ROW = 24


class Row(Sheet):
    def __init__(self, box, tr, data):
        super().__init__()
        self.log, self.data, self.lid = box, data, data["lid"]
        self.setObjectName("block")
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumHeight(LEAST_ROW)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.menu_at)
        lay = QVBoxLayout(self)
        self.what = QLabel(data["what"])
        self.short = QLabel(data["short"])
        self.short.setObjectName("muted")
        self.mark = QLabel()
        cp.say(self.mark, tr("fight.cancelled"), cp.WARNING)
        for label in (self.what, self.short, self.mark):
            label.setWordWrap(True)
            lay.addWidget(label)
        self.mark.setVisible(data["cancelled"])
        if data["cancelled"]:
            for label in (self.what, self.short):
                font = label.font()
                font.setStrikeOut(True)
                label.setFont(font)
        self.setToolTip("\n".join((data["what"],) + tuple(data["changes"])))
        self.details = QWidget()
        self.details.setObjectName("list_inner")
        more = QVBoxLayout(self.details)
        more.setContentsMargins(0, 0, 0, 0)
        key = "fight.redo" if data["cancelled"] else "fight.back"
        self.back = QLabel(tr(key, list=", ".join(data["back"])) if data["back"] else tr("fight.back_none"))
        self.lost = QLabel()
        cp.say(self.lost, "\n".join(data["lost"]), cp.WARNING)
        for label in (self.back, self.lost):
            label.setWordWrap(True)
            more.addWidget(label)
        self.lost.setVisible(bool(data["lost"]))
        self.button = QPushButton(tr("fight.put_back" if data["cancelled"] else "fight.cancel"))
        cp.kind(self.button, cp.PRIMARY)
        self.button.clicked.connect(lambda _=False: box.turn(self.lid, not data["cancelled"]))
        more.addWidget(self.button, 0, Qt.AlignLeft)
        self.damage = None                     # package 87A M6a: the damage of this attack once more
        moment = None if data["cancelled"] else st.of_line(tr, box.session, self.lid)
        if moment is not None:
            text = tr("strike.damage", text=st.button_text(tr, box.session, moment))
            self.damage = cp.by_key(QPushButton(text), "damage")
            self.damage.setToolTip(tr("strike.damage_tip"))
            hc.attach(self.damage, nc.of_moment(tr, box.session, moment), sides=hc.UNDER)
            self.damage.clicked.connect(lambda _=False: rc.throw_damage(box.win, None, moment))
            more.addWidget(self.damage, 0, Qt.AlignLeft)
        self.details.hide()
        lay.addWidget(self.details)

    def open(self, on=None):
        on = self.details.isHidden() if on is None else on
        self.details.setVisible(on)
        self.log.opened = self.lid if on else None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setFocus()
            self.open()
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.open()
            if not self.details.isHidden():
                self.button.setFocus()
        elif event.key() in (Qt.Key_Up, Qt.Key_Down):
            self.log.walk(self, -1 if event.key() == Qt.Key_Up else 1)
        else:
            super().keyPressEvent(event)

    def menu_at(self, pos=None):
        menu = QMenu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        act = menu.addAction(self.log.tr_("fight.rollback"))
        act.triggered.connect(lambda _=False: self.log.rollback(self.lid))
        self.log.menu, self.log.rollback_act = menu, act
        if not self.log.win.quiet:
            popups.menu(menu, self if pos is None else self.mapToGlobal(pos))
        return menu


def _forget(win, session, heard, box):
    """The window it stood over is gone and the log with it: nothing may still call it, the next press makes a new one."""
    def gone(*_):
        session.unsubscribe(heard)
        if id(getattr(win, "fight_log", None)) == box:
            win.fight_log = None
    return gone


class FightLogWindow(SizedDialog, QDialog):
    LEAST = (460, 420)

    def __init__(self, win, parent):
        super().__init__(parent)
        self.win, self.session = win, win.session
        self.opened, self.menu, self.rollback_act, self.rows = None, None, None, []
        lay = QVBoxLayout(self)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        lay.addWidget(self.scroll, 1)
        self.message = QLabel()
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        lay.addWidget(self.message)
        self.session.subscribe(self._heard)
        self.destroyed.connect(_forget(win, self.session, self._heard, id(self)))
        self.rebuild()
        self.setup_size(win, KEY)
        place = dict(self.session.setting(PLACE) or {}).get(KEY)
        if place:
            screen = self.screen().availableGeometry()
            self.move(max(screen.left(), min(int(place[0]), screen.right() - self.width())),
                      max(screen.top(), min(int(place[1]), screen.bottom() - self.height())))

    def tr_(self, key, **params):
        return self.win.tr(key, **params)

    def _heard(self, _topics):
        if self.isVisible():
            self.rebuild()

    def rebuild(self):
        focus = next((r.lid for r in self.rows if r.hasFocus() or r.button.hasFocus()), None)
        self.setWindowTitle(self.tr_("fight.title"))
        inner = QWidget()
        inner.setObjectName("list_inner")
        lay = QVBoxLayout(inner)
        self.rows, last = [], None
        data = ft.view(self.session, self.tr_) if self.session.character is not None else ()
        for d in data:
            if d["round"] != last:
                last = d["round"]
                head = QLabel(self.tr_("fight.round", n=last))
                head.setObjectName("block_title")
                lay.addWidget(head)
            row = Row(self, self.tr_, d)
            lay.addWidget(row)
            self.rows.append(row)
            if d["lid"] == self.opened:
                row.details.show()
        if not data:
            empty = QLabel(self.tr_("fight.empty"))
            empty.setWordWrap(True)
            lay.addWidget(empty)
        lay.addStretch(1)
        self.scroll.setWidget(inner)
        for row in self.rows:
            if row.lid == focus:
                row.setFocus()

    def showEvent(self, event):
        self.rebuild()
        super().showEvent(event)
        if self.rows:
            self.rows[0].setFocus()

    def walk(self, row, step):
        i = self.rows.index(row) + step
        if 0 <= i < len(self.rows):
            self.rows[i].setFocus()
            self.scroll.ensureWidgetVisible(self.rows[i])

    def _done(self, r):
        text = "" if r.ok else i18n.text_for(r, self.win.lang())
        cp.say(self.message, text, cp.ERROR)
        self.message.setVisible(bool(text))
        return r

    def turn(self, lid, cancel):
        return self._done(self.session.fight_turn_line(lid, cancel))

    def rollback(self, lid):
        return self._done(self.session.fight_rollback(lid))

    def done(self, result):
        places = dict(self.session.setting(PLACE) or {})
        places[KEY] = [self.x(), self.y()]
        self.win.set_setting(PLACE, places)
        super().done(result)


def open_log(win, parent=None):
    """The one window of a main window; shown (or raised) over `parent` (the window the button stands in)."""
    box = getattr(win, "fight_log", None)
    if box is None or box.parentWidget() is not (parent or win):
        box = win.fight_log = FightLogWindow(win, parent or win)
    if not win.quiet:
        box.show()
        box.raise_()
        box.activateWindow()
    else:
        box.rebuild()
    return box
