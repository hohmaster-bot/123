"""The pictures of the items and of the doll slots (package 69 C): line art kept as data (data/slot_icons.json, drawn for
this program), painted in a colour of the theme. An item with its own picture (the image registry, image_for
"item:<iid>") shows it instead; an item without one shows the picture of its slot TYPE, a consumable a scroll, a base
item a house, unarmed combat a fist."""
import io
import json
import os

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

from wp.app import gear_data as gd

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "slot_icons.json")
SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="%s" fill="none" stroke="%s" '
       'stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def load(path=PATH):
    with io.open(path, encoding="utf-8") as f:
        return json.load(f)


DATA = load()
_CACHE = {}


def pixmap(kind, color, size, line="1.5"):
    """The line picture of a slot type (or consumable / base / unarmed / figure) in the colour."""
    return path_pixmap(DATA["icons"][kind], color, size, line)


def path_pixmap(path, color, size, line="1.5"):
    """The line picture of path data (24 x 24; the commands of the quick panel too, package 74)."""
    key = (path, color, size, line)
    if key not in _CACHE:
        pm = QPixmap(size, size)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        QSvgRenderer(QByteArray((SVG % (path, color, line)).encode("ascii"))).render(
            p, QRectF(0, 0, size, size))
        p.end()
        _CACHE[key] = pm
    return _CACHE[key]


def own_pixmap(session, iid, size):
    """The item's own picture, or None."""
    path = gd.picture(session, iid)
    pm = QPixmap(path) if path else None
    if pm is None or pm.isNull():
        return None
    return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)


def item_pixmap(session, it, gear, color, size):
    return own_pixmap(session, it.iid, size) or pixmap(gd.icon_kind(it, gear), color, size)


def item_icon(session, it, gear, color, size, chosen=None):
    """chosen: the colour on a selected row."""
    icon = QIcon(item_pixmap(session, it, gear, color, size))
    if chosen:
        icon.addPixmap(item_pixmap(session, it, gear, chosen, size), QIcon.Selected)
    return icon
