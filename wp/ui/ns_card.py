"""The card of the new main screen (package 94 B.10; the drawing ergo_card_damage_hidden.html): a small window beside what it
belongs to, as large as its content, never remembered; one at a time (win.card); a press beside it or Esc closes it.

Card = the frame with its parts: head(name, total), row(name, value), rule(), note(text), button(text, do), pair(...), field(...).
A button that DOES something closes the card first (keep=True: it stays and is filled again). at(widget) shows it.
A card is filled by a function fill(card), so it can be filled again after a command (reload)."""
from PySide6.QtCore import QEvent, QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLineEdit, QScrollArea, QVBoxLayout, QWidget

import shiboken6

from wp.i18n import i18n
from wp.ui import components as cp
from wp.ui import hover_card as hc
from wp.ui import ns_kit as nk

SHARE = 0.6                            # at most this part of the window is the height of the list (the drawing: 60 %)
SIDES = ("below", "right", "left", "above")
SCROLL_AIR = 4                         # px between the rows and the scroll bar


class Card(QFrame):
    def __init__(self, win, fill, width="card"):
        super().__init__(win, Qt.Popup | Qt.FramelessWindowHint)
        self.setObjectName("number_card")
        self.win, self.filler, self.anchor = win, fill, None
        self.scale = float(win.session.setting("ui_scale"))
        self.wide = nk.px(self.scale, width)
        self.setAttribute(Qt.WA_DeleteOnClose, not win.quiet)
        self.outer = QVBoxLayout(self)
        nk.margins(self.outer, self.scale)
        self.outer.setSpacing(nk.px(self.scale, "between_y"))
        self.closed = False
        self.build()

    # ------------------------------------------------------------ the content
    def build(self):
        nk.clear(self.outer)
        self.buttons, self.rows, self.fields, self.notes = {}, [], {}, []
        self.name = self.total = self.message = None
        self.list, self.inner, self.area = None, None, None
        self.filler(self)
        self.message = nk.label("", "word")
        self.message.setObjectName("message")
        self.message.setWordWrap(True)
        self.message.hide()
        self.outer.addWidget(self.message)
        self.fit()

    def reload(self):
        if shiboken6.isValid(self) and not self.closed:
            self.build()
            if self.anchor is not None and self.isVisible():
                self.place(self.anchor)

    def head(self, name, total="", tone=""):
        line = QHBoxLayout()
        line.setSpacing(nk.px(self.scale, "between_x"))
        self.name = nk.Elided(name, "value", Qt.ElideMiddle)
        self.total = nk.label(total, "value", Qt.AlignRight)
        nk.paint(self.total, "tone", tone)
        line.addWidget(self.name, 1)
        line.addWidget(self.total)
        self.outer.addLayout(line)

    def _rows(self):
        """The list of the rows: scrolls inside when it is long."""
        if self.list is None:
            self.inner = QWidget()
            self.inner.setObjectName("card_inner")
            self.list = QVBoxLayout(self.inner)
            self.list.setContentsMargins(0, 0, 0, 0)
            self.list.setSpacing(0)
            self.area = QScrollArea()
            self.area.setObjectName("list_area")
            self.area.setWidgetResizable(True)
            self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.area.setWidget(self.inner)
            self.outer.addWidget(self.area)
        return self.list

    def row(self, name, value="", tip="", muted=False, tail=()):
        """"source, number"; tail = widgets in the place of the number (a field, a cross)."""
        w = QWidget()
        w.setObjectName("card_inner")
        w.setFixedHeight(nk.px(self.scale, "card_row"))
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(nk.px(self.scale, "between_x"))
        a = nk.Elided(name, "word" if muted else "line", Qt.ElideMiddle)
        lay.addWidget(a, 1)
        b = nk.label(str(value), "word" if muted else "line", Qt.AlignRight)
        if value != "":
            lay.addWidget(b)
        for t in tail:
            lay.addWidget(t)
        if tip:
            w.setToolTip(tip)
        self._rows().addWidget(w)
        self.rows.append((name, str(value)))
        return w

    def note(self, text, ns="word"):
        w = nk.label(text, ns)
        w.setWordWrap(True)
        w.setMaximumWidth(self.wide - 2 * nk.px(self.scale, "pad_x"))
        self._rows().addWidget(w)
        self.notes.append(text)
        return w

    def rule(self):
        self.outer.addWidget(nk.line())

    def _button(self, key, text, do, kind="", tip="", enabled=True, keep=False, checked=None):
        b = nk.Button(text, "b", kind)
        b.setToolTip(tip)
        b.setEnabled(bool(enabled))
        if checked is not None:
            b.setCheckable(True)
            b.setChecked(bool(checked))
        b.clicked.connect(lambda _=False: self.press(do, keep))
        self.buttons[key] = b
        return b

    def button(self, key, text, do, **more):
        self.outer.addWidget(self._button(key, text, do, **more))
        return self.buttons[key]

    def line(self, *made):
        """Several buttons or fields side by side, equally wide; made = the widgets or (key, text, do, {more})."""
        lay = QHBoxLayout()
        lay.setSpacing(nk.px(self.scale, "between_x"))
        for m in made:
            w = m if isinstance(m, QWidget) else self._button(m[0], m[1], m[2], **(m[3] if len(m) > 3 else {}))
            lay.addWidget(w, 1)
        self.outer.addLayout(lay)

    def field(self, key, text="", enter=None, hint=""):
        f = QLineEdit(text)
        f.setProperty("ns", "field")
        f.setPlaceholderText(hint)
        if enter is not None:
            f.returnPressed.connect(enter)
        self.fields[key] = f
        return f

    def named(self, word, widget):
        """"How much [field]"."""
        lay = QHBoxLayout()
        lay.setSpacing(nk.px(self.scale, "between_x"))
        w = nk.label(word, "line")
        w.setFixedWidth(self.wide // 4)
        lay.addWidget(w)
        lay.addWidget(widget, 1)
        self.outer.addLayout(lay)

    # ------------------------------------------------------------ what it does
    def press(self, do, keep=False):
        if not keep:
            self.close()
        r = do()
        if keep:
            self.answer(r)
        return r

    def answer(self, r):
        """A command from inside the card: its refusal is said here, else the card shows the new numbers."""
        if r is not None and hasattr(r, "ok") and not r.ok:
            self.say(i18n.text_for(r, self.win.lang()))
            return r
        self.reload()
        return r

    def say(self, text):
        self.win.messages.append(text)
        if self.message is not None and shiboken6.isValid(self.message):
            cp.say(self.message, text, cp.ERROR)
            self.message.show()
            self.fit()

    # ------------------------------------------------------------ its size and place
    def fit(self):
        self.setFixedWidth(self.wide)
        for w in self.findChildren(QWidget):
            w.ensurePolished()
        if self.inner is not None:
            self.list.activate()
            most = int(self.win.height() * SHARE)
            room = self.wide - 2 * nk.px(self.scale, "pad_x")
            need = max(self.list.totalSizeHint().height(),
                       self.list.totalHeightForWidth(room) if self.list.hasHeightForWidth() else 0)
            self.area.setFixedHeight(max(1, min(most, need)))
            over = need > most
            self.area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn if over else Qt.ScrollBarAlwaysOff)
            self.list.setContentsMargins(0, 0, SCROLL_AIR if over else 0, 0)
        self.outer.invalidate()
        self.outer.activate()
        self.setFixedHeight(self.outer.totalSizeHint().height() if not self.outer.hasHeightForWidth()
                            else self.outer.totalHeightForWidth(self.wide))

    def place(self, widget):
        self.anchor = widget
        if widget is None or not shiboken6.isValid(widget):
            return
        screen = (widget.screen() or QGuiApplication.primaryScreen()).availableGeometry()
        self.move(hc.place(self.size(), QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size()), screen, SIDES))

    def closeEvent(self, event):
        self.closed = True
        if getattr(self.win, "card", None) is self:
            self.win.card = None
        super().closeEvent(event)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.StyleChange and not self.closed and self.outer.count():
            QTimer.singleShot(0, self, self.fit)


def show(win, fill, widget=None, width="card"):
    """One card at a time; a quiet window (the tests) gets it without a popup."""
    old = getattr(win, "card", None)
    if old is not None and shiboken6.isValid(old):
        old.close()
    win.card = card = Card(win, fill, width)
    if not win.quiet:
        card.place(widget if widget is not None else win)
        card.show()
    else:
        card.anchor = widget
    return card


def actions(win, widget, title, entries, words=""):
    """The card in the place of a right click menu: entries = ((key, text, do), ...)."""
    def fill(card):
        card.head(title)
        if words:
            card.note(words)
        for key, text, do in entries:
            card.button(key, text, do)
    return show(win, fill, widget)


def of_menu(win, widget, title, menu, before=None):
    """What a right click menu held, as the buttons of a card (rule 1: the right button = the card). before(card) fills what stands
    above the buttons. A menu inside the menu = a button that shows its own entries."""
    from PySide6.QtWidgets import QWidgetAction

    state = {"menu": menu}

    def fill(card):
        now = state["menu"]
        if title:
            card.head(title)
        if before is not None and now is menu:
            before(card)
        for i, a in enumerate(now.actions()):
            if a.isSeparator() or isinstance(a, QWidgetAction) or not a.isVisible():
                continue
            text = a.text().replace("&&", "&")
            if a.menu() is not None:
                card.button("menu:%d" % i, text + " " + nk.PLAY, lambda m=a.menu(): state.update(menu=m), keep=True)
            else:
                card.button("act:%d" % i, text, lambda a=a: a.trigger(), enabled=a.isEnabled(), tip="" if a.toolTip() == a.text() else a.toolTip(),
                            checked=a.isChecked() if a.isCheckable() else None)
        if now is not menu:
            card.button("back", nk.LEFT + " " + win.tr("card.back"), lambda: state.update(menu=menu), keep=True)
    card = show(win, fill, widget)
    menu.setParent(card)                   # it lives as long as the card
    card.menu = menu
    return card


def popup(win, widget, title, menu, pos):
    """A right click menu of the tabs, the cells, the skills; pos = the point in the widget. On the new main screen (rule 1: the right
    button = the card) the same entries stand in a card; a row that is a number (widget.number_of) shows the card of the number."""
    from wp.ui import screen_pick
    if not screen_pick.is_new(win):
        menu.popup(widget.mapToGlobal(pos))
        return None
    near = getattr(widget, "near", None)
    if near is None:
        near = widget.near = QWidget(widget)
        near.setAttribute(Qt.WA_TransparentForMouseEvents)
    near.setGeometry(pos.x(), pos.y(), 1, 1)
    number = getattr(widget, "number_of", lambda: "")()
    if number:
        from wp.ui.ns_number import open_card
        return open_card(win, number, near)
    return of_menu(win, near, title, menu)
