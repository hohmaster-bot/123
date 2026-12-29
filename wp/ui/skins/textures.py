"""The textures of the skins (package 97): PNG files made once from the drawings (Wp_claude/tools/make_skin_images.py), never computed here."""
import functools
import os

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QPixmap

from wp.theme import qss

FOLDER = os.path.join(qss.FOLDER, "skins")


@functools.lru_cache(maxsize=None)
def picture(name):
    return QPixmap(os.path.join(FOLDER, name + ".png"))


def tile(p, r, name):
    got = picture(name)
    if not got.isNull():
        p.drawTiledPixmap(QRectF(r), got, QPointF(0, 0))
