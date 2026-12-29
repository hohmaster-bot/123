"""The skins (package 97): a theme with the field "skin" is painted by one class of its own; every other theme is calm: its look is the style
sheet alone. A skin = its entry in wp/theme/data/themes.json (colours, "skin", "overlay" = the colours of Lite and of the wheels) and one
class here (PAINTERS). Nobody outside this folder asks which skin it is: a widget calls now() and, if there is a painter, hands it its
rectangle and its state as data (State); the painter stays inside this rectangle, so no box ever changes.

dress(tokens, scale) = the window (or Lite) put on its style sheet; now() = the painter or None. fonts() = the shipped fonts, once."""
import os
from collections import namedtuple

from PySide6.QtCore import QRect
from PySide6.QtGui import QFontDatabase, QPen

from wp.theme import qss
from wp.ui.skins.base import tint     # noqa: F401 - a colour of a token as a QColor

State = namedtuple("State", "on over down off focus main danger armed dash", defaults=(False,) * 9)
PAINTERS = {"gold": "wp.ui.skins.gold:Gold", "neon": "wp.ui.skins.neon:Neon", "parchment": "wp.ui.skins.parchment:Parchment"}
FONTS = os.path.join(qss.FOLDER, "fonts")
NOW = {"painter": None, "made": {}, "fonts": False}


def fonts():
    """The fonts of the skins (SIL OFL, wp/theme/data/fonts): put into Qt when a skin is first shown, not at every start."""
    if not NOW["fonts"]:
        NOW["fonts"] = True
        for name in sorted(os.listdir(FONTS)):
            if name.endswith(".ttf"):
                QFontDatabase.addApplicationFont(os.path.join(FONTS, name))


def painter(name):
    """The painter of a skin, made once; None = no such skin (a theme of a later version): calm."""
    if name not in PAINTERS:
        return None
    if name not in NOW["made"]:
        module, cls = PAINTERS[name].split(":")
        NOW["made"][name] = getattr(__import__(module, fromlist=[cls]), cls)()
    return NOW["made"][name]


def fresh(tokens):
    """A painter of its own for one small picture: that of the window keeps its colours; None = calm."""
    name = str(tokens.get("skin", ""))
    if painter(name) is None:
        return None
    p = type(painter(name))()
    p.dress(tokens, 1.0)
    return p


def pen(color, wide):
    return QPen(color, wide)


def dress(tokens, scale):
    p = NOW["painter"] = painter(str(tokens.get("skin", "")))
    if p is not None:
        p.dress(tokens, scale)
    return p


def now():
    return NOW["painter"]


def state(w, **more):
    """What a widget is like now, as data."""
    got = dict(over=w.underMouse(), off=not w.isEnabled(), focus=w.hasFocus())
    got.update(more)
    if got["off"]:
        got["over"] = False
    return State(**got)


def frame(w, p, kind="panel"):
    """The background of a block, a card or a plate of Lite; True = painted (its style sheet is not asked)."""
    look = now()
    if look is None:
        return False
    look.sheet(p, QRect(0, 0, w.width(), w.height()), kind, w.devicePixelRatioF())      # a block may use the name rect for itself
    return True
