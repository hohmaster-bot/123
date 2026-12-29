"""The portrait in the header of the new main screen (package 94B R6): the picture cut to a square, or the first letters of the name on
the colour of the class. A press chooses a picture (it is copied into the pictures of the program), the card moves the face or takes
the picture away."""
from PySide6.QtCore import QRect, QRectF, Qt
from PySide6.QtGui import QFont, QImageReader, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QWidget

from wp.app import state_facts as sf
from wp.ui import hero_memory as hm
from wp.ui import ns_card as nc
from wp.ui import ns_kit as nk
from wp.ui import ns_look as lk
from wp.ui import skins

PICTURE, PLACE = "char_portrait", "char_portrait_at"
MIDDLE = (50, 50)                      # percent: which part of a long picture is seen
STEP, WHOLE = 10, 100
FILES = "PNG, JPG, WEBP (*.png *.jpg *.jpeg *.webp)"
COLORS = ("mana", "balance", "spirit", "pool", "comfort", "morale")       # the colours of the classes, in their order
SHADE = 0.45                           # how strong the colour lies on the ground
LETTERS, LETTER_PX = 2, 24
RIM, ROUND_PX = 5, 18                 # px at 100 %: round the frame of a skin; the letters in it


def letters(name):
    words = [w.strip("\u00ab\u00bb\"'()") for w in name.split()]
    return "".join(w[0] for w in words if w)[:LETTERS].upper()


class Face(QWidget):
    def __init__(self, block):
        super().__init__()
        self.block, self.pixmap, self.path, self.at, self.words, self.shade = block, None, "", MIDDLE, "", 0
        self.setProperty("look", lk.OPEN)
        self.setCursor(Qt.PointingHandCursor)

    def show_data(self, tr, session, name):
        ch = session.character
        self.words, self.at = letters(name), tuple(hm.get(session, PLACE, MIDDLE))
        self.shade = sum(ord(c) for c in ch.class_id) % len(COLORS) if ch.class_id else None
        iid = hm.get(session, PICTURE, "")
        path = sf.picture(session, iid)
        if path != self.path:
            self.path, reader = path, QImageReader(path)
            reader.setAutoTransform(True)
            got = QPixmap.fromImageReader(reader) if path else QPixmap()
            self.pixmap = None if got.isNull() else got
        self.setToolTip(tr("ns.portrait_tip"))
        self.setAccessibleName(name)
        self.update()

    def part(self):
        """The square of the picture that is seen."""
        w, h = self.pixmap.width(), self.pixmap.height()
        side = min(w, h)
        return QRect((w - side) * self.at[0] // WHOLE, (h - side) * self.at[1] // WHOLE, side, side)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        if skins.now() is not None:
            return self._round(p, skins.now())
        if self.pixmap is not None:
            p.drawPixmap(self.rect(), self.pixmap, self.part())
        else:
            p.fillRect(self.rect(), lk.ink("chip_neutral"))
            if self.shade is not None:
                p.setOpacity(SHADE)
                p.fillRect(self.rect(), lk.ink(COLORS[self.shade]))
                p.setOpacity(1.0)
            f = QFont(self.font())
            f.setPixelSize(lk.size(LETTER_PX))
            f.setWeight(QFont.DemiBold)
            p.setFont(f)
            p.setPen(lk.ink("text"))
            p.drawText(self.rect(), Qt.AlignCenter, self.words)
        p.end()

    def _round(self, p, look):
        """In a skin: the picture or the letters in the round frame of the drawing (package 100)."""
        p.setRenderHint(QPainter.Antialiasing)
        x, y, r = self.width() / 2, self.height() / 2, min(self.width(), self.height()) / 2 - lk.size(RIM)
        near = look.locket(p, x, y, r)
        ring, box = QPainterPath(), QRectF(x - near, y - near, 2 * near, 2 * near)
        ring.addEllipse(box)
        p.save()
        p.setClipPath(ring)
        if self.pixmap is not None:
            p.drawPixmap(box, self.pixmap, QRectF(self.part()))
        else:
            f = QFont(self.font())
            f.setPixelSize(lk.size(ROUND_PX))
            f.setWeight(QFont.DemiBold)
            p.setFont(f)
            p.setPen(lk.ink("text"))
            p.drawText(box, Qt.AlignCenter, self.words)
        p.restore()
        look.locket_rim(p, x, y, r)
        p.end()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self.rect().contains(event.position().toPoint()):
            self.choose() if event.button() == Qt.LeftButton else self.card() if event.button() == Qt.RightButton else None

    def choose(self):
        win = self.block.win
        path = win.ask_path(win.tr("creature.picture"), kinds=FILES) if win.session.character is not None else ""
        if not path:
            return None
        r = win.session_settings("image_add", source=path, name=win.session.character.name or win.session.name or "portrait", kind="picture",
                                 user_folder=win.session.user_dir)
        if not r.ok:
            return r
        hm.put(win, PLACE, list(MIDDLE))
        return hm.put(win, PICTURE, r.info["id"])

    def move_face(self, dx, dy):
        at = [max(0, min(WHOLE, v + d * STEP)) for v, d in zip(self.at, (dx, dy))]
        return hm.put(self.block.win, PLACE, at)

    def card(self):
        win = self.block.win
        tr = win.tr

        def fill(card):
            card.head(tr("identity.portrait"))
            card.button("choose", tr("ns.portrait_choose"), self.choose)
            if self.pixmap is not None:
                w, h = self.pixmap.width(), self.pixmap.height()
                back, on = ((-1, 0), (1, 0)) if w > h else ((0, -1), (0, 1))
                if w != h:
                    signs = (nk.LEFT, nk.RIGHT) if w > h else (nk.UP, nk.DOWN)
                    card.line(("back", signs[0], lambda: self.move_face(*back), {"keep": True, "tip": tr("ns.portrait_move")}),
                              ("on", signs[1], lambda: self.move_face(*on), {"keep": True, "tip": tr("ns.portrait_move")}))
                card.button("drop", tr("ns.portrait_drop"), lambda: hm.put(win, PICTURE, ""))
        return nc.show(win, fill, self)
