"""The button of the new main screen (package 94B): the frame comes from the style sheet, the words, the lamp, the arrows and the numbers
at the right edge are drawn here, so nothing is cut and no word moves when the state changes."""
from PySide6.QtCore import QEvent, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QFont, QFontMetrics, QIcon, QPainter, QPalette, QPen
from PySide6.QtWidgets import QPushButton, QSizePolicy, QStyle, QStyleOptionButton, QStylePainter, QToolTip

from wp.i18n import abbreviations as ab
from wp.ui import components as cp
from wp.ui import ns_look as lk
from wp.ui import skins
from wp.ui.hover_card import PROP

AIR = 6                                # px of a button that its word never takes: the border and the smallest padding, both sides
SMALLEST = 12                          # px: no text is smaller
LEAST = 26                             # px: the narrowest button with a word of its own
ENDS, CLOSEST = 4, -1.0               # px at 100 %: what the ends of a painted button take from words at its edge; how close letters may stand
MOODS = {"good": True, "bad": False}
SQUARES = {"action_square": (True, False), "reaction_square": (True, True), "action_spent": (False, False), "reaction_spent": (False, True)}      # (free, a reaction)
KEEP_AIR, CORNER = 5, 3               # px at 100 %: the air on each side of words beside a sign (package 100); what the cut corner of a skin takes
MOOD, MOOD_EDGE = 21, 3                # px at 100 %: the place of the arrow of a good or a bad status; its coloured edge in a plain style
BARE = ("flat", "number", "plain")     # package 97: words without a frame
FLAT_NS = ("flat", "number", "dash", "arrow", "square")      # buttons without the thick edge of a key


class Button(QPushButton):
    """A button of the grid. asked = the right button of the mouse (the card). look = one of the six kinds (ns_look.py).

    sign = the arrow in its own part at the right (open, or a lamp with a list); lead = a drawn sign before the word; mark = a drawn
    sign at the right end; tail = words at the right edge (a number, a price): they are never cut, the name gives way first."""
    asked = Signal()
    crossed = Signal()                     # package 101, B2: a press on the cross at the right end (sign = lk.CROSS); the rest of the button is a button
    wide, short, sign, lead, mark, tail, tail_strong, rank = 0, "", "", "", "", "", False, ""
    mood = ""                              # package 100: "good" / "bad" of a status: a green or a red plate with an arrow, in a plain style an edge

    def __init__(self, text="", ns="b", kind="", look=lk.ACT):
        super().__init__(ab.shown(text))
        self.setProperty("ns", ns)
        self.setProperty("look", look)
        if look == lk.OPEN:
            self.sign = lk.DOWN
        if kind:
            cp.kind(self, kind)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)

    def setText(self, text):
        super().setText(ab.shown(text))

    def setToolTip(self, text):
        super().setToolTip(ab.shown(text))

    def dress(self, look, sign=None):
        lk.look(self, look)
        self.sign = (lk.DOWN if look == lk.OPEN else "") if sign is None else sign
        self.update()
        return self

    def setFixedWidth(self, w):
        """A layout gives no width of its own to an Ignored thing, whatever its least width is."""
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.wide = w
        super().setFixedWidth(w)

    def setFixedSize(self, w, h):
        self.setFixedWidth(w)
        super().setFixedHeight(h)

    def sizeHint(self):
        """The style sheet takes the least width back when it dresses the button: the layout asks here."""
        got = super().sizeHint()
        return QSize(self.wide, got.height()) if self.wide else got

    # ------------------------------------------------------------ the places inside
    def is_look(self, *names):
        return self.property("look") in names

    def plated(self):
        """A good or a bad status in a skin: a plate of its own with an arrow, no other sign (the drawing)."""
        return self.mood in MOODS and skins.now() is not None

    def left(self):
        """Do the words begin at the left edge?"""
        return self.plated() or self.is_look(lk.LAMP) or bool(self.tail) or self.property("left") is True

    def face(self):
        """The font of the words; the chosen one is bold, the room is always counted for the bold one: nothing jumps."""
        f = QFont(self.font())
        if self.is_look(lk.PICK, lk.TAB):
            f.setWeight(QFont.DemiBold)
        return self.closer(f)

    def closer(self, f):
        """The letters of a skin are a little wider: a word that would be cut stands closer (package 97); not enough = one px smaller, never
        under the least text."""
        room = self.width() - sum(self.sides()) - 1
        for words in (self.text(), self.short) if self.short else (self.text(),):
            g, n = QFont(f), max(1, len(words))
            wide = QFontMetrics(g).horizontalAdvance(words)
            if wide > room and (room - wide) / n < CLOSEST / 2 and g.pixelSize() > SMALLEST:
                g.setPixelSize(g.pixelSize() - 1)
                wide = QFontMetrics(g).horizontalAdvance(words)
            if wide > room:
                least = CLOSEST / 4 if words != self.short and self.short else CLOSEST        # a word with a short form is not squeezed
                g.setLetterSpacing(QFont.AbsoluteSpacing, max(least, (room - wide) / n - 0.02))
            if QFontMetrics(g).horizontalAdvance(words) <= room + 1:
                return g
        return g

    def sides(self):
        """(px before the words, px after them): what the lamp, the signs and the tail take."""
        if self.property("bare") is True:              # the name of a row: words from the very edge (package 97)
            return 0, 0
        if self.plated():
            return lk.size(MOOD), lk.size(KEEP_AIR) + self.part() if self.sign == lk.CROSS else lk.size(KEEP_AIR + CORNER)
        before = after = lk.size(KEEP_AIR) if self.property("section") is True and skins.now() is None else 0 if self.property("ns") == "plain" else AIR // 2 if not self.left() else lk.size(AIR)
        if skins.now() is not None and not self.left() and not self.sign and self.property("ns") == "b":
            before = after = before + (2 if self.is_look(lk.TAB, lk.PICK) else lk.size(KEEP_AIR) + (2 if self.property("kind") == cp.DANGER else 0))      # the double frame, the slanted ends
        if self.is_look(lk.LAMP):
            before = lk.size(lk.LAMP_LEFT + lk.RADIO + lk.LAMP_GAP)
        if self.lead:
            before += lk.size(lk.BIG_SIGN + AIR)
        if self.sign:
            after = self.part() if self.text() else 0
            if self.text() and self.property("ns") in ("b", "small") and not self.left():
                before, after = max(before, lk.size(KEEP_AIR) + (lk.size(CORNER) if skins.now() is not None else 0)), after + lk.size(KEEP_AIR)
        if self.mood in MOODS:
            before = max(before, lk.size(MOOD_EDGE + KEEP_AIR))
        if self.mark:
            after += lk.size(lk.BIG_SIGN + lk.BIG_AIR)
        if self.tail:
            after += QFontMetrics(self.tail_font()).horizontalAdvance(self.tail) + lk.size(AIR)
        if self.left() and skins.now() is not None and self.property("ns") not in BARE:       # package 97: the ends of a painted button are not square
            before += lk.size(ENDS)
            after += lk.size(ENDS) if self.tail else 0
        return before, after

    def part(self):
        """The px of the part of the sign."""
        return lk.size(lk.CROSS_PART if self.sign == lk.CROSS and skins.now() is None else lk.SIGN_PART)

    def on_cross(self, pos):
        return self.sign == lk.CROSS and self.isEnabled() and self.rect().contains(pos) and pos.x() >= self.width() - self.part()

    def tail_font(self):
        f = QFont(self.font())
        if self.tail_strong:
            f.setWeight(QFont.DemiBold)
        return f

    def room(self):
        before, after = self.sides()
        return self.width() - before - after - (self.iconSize().width() + AIR if self.pictured() else 0)

    def pictured(self):
        """The picture is drawn: it goes when the word (its short form) has no room beside it."""
        if self.icon().isNull():
            return False
        words = QFontMetrics(self.face()).horizontalAdvance(self.short or self.text())
        free = self.width() - sum(self.sides())
        return words <= free - self.iconSize().width() - AIR or words > free

    def shown_text(self):
        """The whole text, else its short form (short), else the end goes."""
        m, room = QFontMetrics(self.face()), self.room()
        words = self.short if self.short and m.horizontalAdvance(self.text()) > room else self.text()
        return m.elidedText(words, Qt.ElideRight, room)

    def cut(self):
        return self.shown_text() not in (self.text(), self.short)

    def minimumSizeHint(self):
        return QSize(self.wide or 1, super().minimumSizeHint().height())

    # ------------------------------------------------------------ how it looks
    def ink(self):
        if not self.isEnabled():
            return lk.ink("disabled_text")
        if self.plated():
            return skins.now().q("#ffffff")
        if skins.now() is not None and self.objectName() in SQUARES:
            return skins.now().jewel_ink(SQUARES[self.objectName()][0])
        if skins.now() is None and self.is_look(lk.TAB):                   # package 101: the word of the open tab has the colour of its strip
            return lk.ink("tab_open_text" if self.isChecked() else "tab_text")
        if self.isChecked() and (self.is_look(lk.PICK, lk.LAMP) or skins.now() is not None and not self.is_look(lk.TAB)):
            return lk.ink("thumb_text")
        return self.palette().color(QPalette.Active, QPalette.ButtonText)

    def _square(self, p):
        """An action or a reaction in a plain style (package 101, A6): there = filled with its sign, spent = hollow. No key edge."""
        free, reaction = SQUARES[self.objectName()]
        frame, r = lk.ink("reaction_square" if reaction else "action_square"), QRectF(self.rect())
        if not self.isEnabled():
            frame = lk.ink("disabled_text")
        p.setRenderHint(QPainter.Antialiasing)
        line = max(1, lk.size(2))
        p.setPen(QPen(lk.ink("text") if self.hasFocus() or self.underMouse() else frame, line))
        p.setBrush(frame if free else lk.ink("number"))
        p.drawRoundedRect(r.adjusted(line / 2, line / 2, -line / 2, -line / 2), lk.size(3), lk.size(3))
        if free:
            side = lk.size(lk.BIG_SIGN)
            lk.sign(p, QRect((self.width() - side) // 2, (self.height() - side) // 2, side, side), lk.SHIELD if reaction else lk.SWORD, lk.ink("accent_text"))

    def paintEvent(self, _event):
        p, o = QStylePainter(self), QStyleOptionButton()
        if skins.now() is None and self.objectName() in SQUARES:
            return self._square(p)
        if skins.now() is None:
            self.initStyleOption(o)
            o.text, o.icon = "", QIcon()
            p.drawControl(QStyle.CE_PushButton, o)
            if self.mood in MOODS:
                p.fillRect(QRect(1, 2, lk.size(MOOD_EDGE), self.height() - 5), lk.ink("stat_good" if MOODS[self.mood] else "stat_bad"))
        else:
            self._skin(p)
        r, color = QRect(self.rect()), self.ink()
        if self.is_look(lk.ACT) and self.property("ns") not in FLAT_NS:          # the face of a key stands over its thick edge
            down = 2 if self.isDown() else 0
            r = r.adjusted(0, 1 + down, 0, -3 + down)
        if self.rank:
            lk.rank(p, self.rect(), self.rank)
        before, after = self.sides()
        self._signs(p, r, color)
        if self.is_look(lk.LAMP):
            side = lk.size(lk.RADIO)
            lk.lamp(p, QRect(lk.size(lk.LAMP_LEFT + (ENDS if skins.now() is not None else 0)), r.y() + (r.height() - side) // 2, side, side), self.isChecked(), self.isEnabled())
        words, f = self.shown_text(), self.face()
        if self.is_look(lk.PICK, lk.TAB) and not self.isChecked():
            f = self.closer(QFont(self.font()))
        wide = QFontMetrics(f).horizontalAdvance(words)
        picture = self.iconSize().width() + AIR if self.pictured() else 0
        first = before - (lk.size(lk.BIG_SIGN + AIR) if self.lead else 0)
        whole = wide + picture + before - first
        x = first if self.left() else first + max(0, (self.width() - first - after - whole) // 2)
        if self.lead:
            side = lk.size(lk.BIG_SIGN)
            lk.sign(p, QRect(x, r.y() + (r.height() - side) // 2, side, side), self.lead, color)
            x += before - first
        if picture:
            side = self.iconSize()
            self.icon().paint(p, x, r.y() + (r.height() - side.height()) // 2, side.width(), side.height(), Qt.AlignCenter,
                              QIcon.Normal if self.isEnabled() else QIcon.Disabled)
            x += picture
        p.setFont(f)
        p.setPen(color)
        p.drawText(QRect(x, r.y(), wide + 2, r.height()), Qt.AlignVCenter | Qt.AlignLeft | Qt.TextSingleLine, words)

    def _skin(self, p):
        """The frame by the painter of the skin (package 97); the words stay where they are."""
        ns, look = self.property("ns"), self.property("look")
        st = skins.state(self, on=self.isChecked(), down=self.isDown(), main=self.property("kind") == cp.PRIMARY, danger=self.property("kind") == cp.DANGER,
                         armed=self.property("armed") in (True, "true"), dash=ns == "dash")
        if ns == "digit":                               # a strip of digits: what cannot be paid is only paler
            st = st._replace(off=False)
        if self.plated() and self.isEnabled():
            return skins.now().status(p, self.rect(), MOODS[self.mood], st)
        if self.objectName() in SQUARES:
            return skins.now().jewel(p, self.rect(), *SQUARES[self.objectName()], st)
        if ns in BARE or self.property("inside") is True:          # no frame of its own: only the mouse and the keyboard are seen
            st = st._replace(off=False, main=False, danger=False)
            return skins.now().bare(p, self.rect(), st)
        return skins.now().button(p, self.rect(), look, st, flat=ns in FLAT_NS)

    def quiet(self, color):
        """The colour of the tail: muted, but on the dark filling of a skin that of the word."""
        return color if skins.now() is not None and (self.isChecked() or self.property("kind") == cp.PRIMARY) else lk.ink("muted")

    def _signs(self, p, r, color):
        """What stands at the right end: the arrow in its part, the sign of the mode, the number or the price."""
        right = self.width()
        if self.sign and (not self.plated() or self.sign == lk.CROSS):
            part, side = self.part() if self.text() else self.width(), lk.size(lk.SIGN)
            kind = lk.UP if self.property("shown") and self.sign == lk.DOWN else self.sign
            lk.sign(p, QRect(right - part + (part - side) // 2, r.y() + (r.height() - side) // 2, side, side), kind, color)
            right -= part
            if self.text() and self.property("ns") != "plain":
                p.fillRect(right, 1, 1, self.height() - 2, lk.ink("control_outline"))
        if self.mark:
            side = lk.size(lk.BIG_SIGN)
            right -= side + lk.size(lk.BIG_AIR)
            lk.sign(p, QRect(right, r.y() + (r.height() - side) // 2, side, side), self.mark, color)
        if self.tail:
            p.setFont(self.tail_font())
            p.setPen(color if self.tail_strong or not self.isEnabled() else self.quiet(color))
            if self.rank == lk.SPECIALISED and self.isEnabled():
                p.setPen(lk.ink("skill_spec_text"))
            right -= lk.size(ENDS) if skins.now() is not None else 0
            p.drawText(QRect(0, r.y(), right - lk.size(AIR), r.height()), Qt.AlignVCenter | Qt.AlignRight, self.tail)

    def event(self, event):
        if event.type() == QEvent.ToolTip and not self.isEnabled() and not self.toolTip() and self.sign in (lk.LEFT, lk.RIGHT) and self.property(PROP) is None:
            QToolTip.showText(event.globalPos(), self.reason(), self)          # an arrow at the end of its number (package 96, point 5)
            return True
        if event.type() == QEvent.ToolTip and self.shown_text() != self.text() and self.property(PROP) is None:
            tip = self.toolTip()
            QToolTip.showText(event.globalPos(), self.text() + ("\n" + tip if tip else ""), self)
            return True
        return super().event(event)

    def reason(self):
        """Why it is grey."""
        if self.isEnabled():
            return ""
        return self.toolTip() or {lk.LEFT: lk.INK["least"], lk.RIGHT: lk.INK["most"]}.get(self.sign, "")

    def mousePressEvent(self, event):
        self.aimed = event.button() == Qt.LeftButton and self.on_cross(event.position().toPoint())
        if not self.aimed:
            super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if self.sign == lk.CROSS and event.key() == Qt.Key_Delete:
            self.crossed.emit()
        else:
            super().keyPressEvent(event)

    def mouseReleaseEvent(self, event):
        if getattr(self, "aimed", False):
            self.aimed = False
            if self.on_cross(event.position().toPoint()):
                self.crossed.emit()
            return
        super().mouseReleaseEvent(event)
        if event.button() == Qt.RightButton and self.rect().contains(event.position().toPoint()):
            self.asked.emit()

    # ------------------------------------------------------------ what a reader of the screen says
    def checkStateSet(self):
        super().checkStateSet()
        self.say()

    def say(self):
        """"Enemy: Undead, on"."""
        if self.is_look(lk.LAMP):
            self.setAccessibleName("%s, %s" % (self.text(), lk.INK["on" if self.isChecked() else "off"]))
        elif self.is_look(lk.PICK) and self.isChecked():
            self.setAccessibleName("%s, %s" % (self.text(), lk.INK["chosen"]))
        elif self.is_look(lk.LAMP, lk.PICK):
            self.setAccessibleName(self.text())


class Word(Button):
    """A button of the six kinds that stands outside the grid, in a form or a window (package 97, C3): as wide as its word. key = its own key
    (it gives the kind: "remove" is dangerous)."""

    def __init__(self, text="", key="", kind="", look=lk.ACT):
        super().__init__(text, "b", kind or (cp.kind_of(key) if key else ""), look=look)
        self.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)

    def natural(self):
        self.ensurePolished()
        picture = 0 if self.icon().isNull() else self.iconSize().width() + AIR
        f = QFont(self.font())
        f.setWeight(QFont.DemiBold)                  # the chosen one is bold: its room is always there
        return max(LEAST, QFontMetrics(f).horizontalAdvance(self.text()) + sum(self.sides()) + picture + lk.size(AIR))

    def sizeHint(self):
        got = super().sizeHint()
        return got if self.wide else QSize(self.natural(), got.height())

    def minimumSizeHint(self):
        return self.sizeHint()
