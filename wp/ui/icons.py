"""Paints the small pictures beside names (package 79b part D): the codes of wp/app/icons.py. About the size of the
text (the theme token "icon": 16 px at 100 %), so no row grows. Weapon pictures are filled shapes of game-icons.net
(wp/app/data/weapon_icons.json, credits in wp/legal/THIRD_PARTY.txt), slot pictures are lines (slot_icons), armor and shields
are a square in a colour of the theme."""
from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from wp.app import icons as ic
from wp.app import org_data
from wp.theme import qss
from wp.ui import look
from wp.ui import slot_icons as si
from wp.ui import stamp

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><path d="%s" fill="%s"/></svg>'
SQUARE_AIR, CORNER = 0.15, 3.0                    # the air round the square, as a part of its place; its corners
_CACHE = {}


def tokens(win, session=None):
    """(the colours of the theme, the side of a small picture in px); without a window: the theme of the session."""
    win = getattr(win, "main", win)        # package 90: the creation window looks as the program it belongs to
    toks = look.tokens(win) if win is not None else qss.scaled(session.theme())
    return toks, int(toks["icon"])


def _painted(key, side, draw):
    if key not in _CACHE:
        pm = QPixmap(side, side)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        draw(p, QRectF(0, 0, side, side))
        p.end()
        _CACHE[key] = pm
    return _CACHE[key]


def weapon_pixmap(name, color, side):
    record = ic.DATA["icons"].get(name) or ic.DATA["icons"][ic.DATA["default"]]
    svg = (SVG % (ic.DATA["view"], ic.DATA["view"], record["path"], color)).encode("ascii")
    return _painted(("w", name, color, side), side, lambda p, box: QSvgRenderer(QByteArray(svg)).render(p, box))


def square_pixmap(color, side):
    def draw(p, box):
        air = side * SQUARE_AIR
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(color))
        p.drawRoundedRect(box.adjusted(air, air, -air, -air), CORNER, CORNER)
    return _painted(("m", color, side), side, draw)


def own_file(path, side):
    """The player's own picture in the box of `side`, or None (the file cannot be read)."""
    key = ("f", path, side)
    if key not in _CACHE:
        pm = QPixmap(path)
        if pm.isNull():
            return None
        _CACHE[key] = pm.scaled(side, side, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    return _CACHE[key]


def pixmap(code, toks, side, ink=None):
    """The picture of a code in the colours `toks`, ink = the colour of the lines and shapes; None = no picture."""
    cut = len(ic.WEAPON_MARK)
    mark, name = code[:cut], code[cut:]
    ink = ink or toks["text"]
    if mark == ic.OWN_MARK:
        found = own_file(name, side)
        if found is not None:
            return found
        mark, name = ic.WEAPON_MARK, ic.COMMON
    if mark == ic.WEAPON_MARK:
        return weapon_pixmap(name, ink, side)
    if mark == ic.SLOT_MARK:
        return si.pixmap(name if name in si.DATA["icons"] else "thing", ink, side)
    if mark == ic.SQUARE:
        return square_pixmap(toks.get("mark_" + ic.colour_of(code), ink), side)
    return None


def thing_pixmap(session, it, gear, toks, side, ink=None):
    """THE picture of a thing (package 84): the doll, the item card; with the stamp of its brand."""
    return stamp.on_picture(pixmap(ic.thing(session, it, gear), toks, side, ink), org_data.stamp(session, it.iid), toks)


def item_icon(session, it, gear, toks, side, ink=None, selected=None, wide=False):
    """wide: the stamp of the brand stands beside the picture (a list of things; the view keeps 2 x side)."""
    sign = org_data.stamp(session, it.iid)

    def one(color):
        pm = pixmap(ic.thing(session, it, gear), toks, side, color)
        return stamp.beside(pm, sign, toks, side) if wide else stamp.on_picture(pm, sign, toks)
    out = QIcon(one(ink))
    if selected:
        out.addPixmap(one(selected), QIcon.Selected)
    return out


def icon(code, toks, side, selected=None):
    """A QIcon of the code; selected = the colour on a selected row."""
    pm = pixmap(code, toks, side)
    if pm is None:
        return QIcon()
    out = QIcon(pm)
    if selected:
        out.addPixmap(pixmap(code, toks, side, selected), QIcon.Selected)
    return out


def weight_words(tr, it):
    """" (heavy armor)" behind a name in a menu, where a second picture has no place."""
    word = ic.word(tr, ic.weight(it))
    return " (%s)" % word if word else ""


def put_weight(cell, code, toks, side, words):
    """The square of the class of weight into a cell of a table (the type, or the last one with numbers), with its hover."""
    if code and cell is not None:
        cell.setIcon(QIcon(pixmap(code, toks, side)))
        cell.setToolTip("\n".join(x for x in (words, cell.toolTip()) if x))


def blank(side):
    """An empty place of the size of a picture: names without one stand in line with the others."""
    pm = QPixmap(side, side)
    pm.fill(Qt.transparent)
    return QIcon(pm)


def size(side):
    return QSize(side, side)
