"""The six kinds of what can be pressed on the new main screen (package 94B, ux5 K1-K4), told by their SHAPE:

act = a key with a thick lower edge: it happens at once; pick = a part of a sunken strip: one of several; tab = no frame, a line below:
only what is seen; lamp = a round lamp at the left: on until it is switched off; count = a number between two arrows; open = flat, a
sign in a part of its own at the right: it opens a list or a window. The frames come from the style sheet (property look); the signs
are drawn here as shapes, not letters of the font, so the room of a word is known. INK = the colours, the scale and the words of the
window (put by window.py)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF

from wp.ui import components as cp
from wp.ui import skins
from wp.ui.skins import arms

LOOKS = ACT, PICK, TAB, LAMP, COUNT, OPEN = ("act", "pick", "tab", "lamp", "count", "open")
DOWN, UP, LEFT, RIGHT, TARGET, CHEVRONS = "down", "up", "left", "right", "target", "chevrons"
CROSS, CROSS_PART = "cross", 24         # package 101, B2: takes a status off; px at 100 % of its part
SWORD, SHIELD = "sword", "shield"      # package 101, A6: a free action, a free reaction
BARS, TURN, BACK = "bars", "turn", "back"          # package 96: the list, the next round, undo
RADIO, RING, LAMP_LEFT, LAMP_GAP = 11, 2, 5, 5       # px at 100 %: the lamp, its ring, the air before and after it
SIGN, SIGN_PART, BIG_SIGN, BIG_AIR = 7, 18, 14, 7    # the arrow of "open", its part with the line, the signs of the modes
FLAT = {UP: ((0, 1), (1, 1), (0.5, 0.35)), DOWN: ((0, 0.25), (1, 0.25), (0.5, 0.9)), LEFT: ((0.75, 0), (0.75, 1), (0.1, 0.5)),
        RIGHT: ((0.25, 0), (0.25, 1), (0.9, 0.5))}
ADVANCED, SPECIALISED = "advanced", "specialised"
CORNER = 7                             # px: the bracket at the upper corners of an advanced skill
WASH = 0.16                            # how strong the wash of the colour begins at the left
INK = {"scale": 1.0, "on": "", "off": "", "chosen": "", "least": "", "most": ""}


def dress(tokens, scale):
    """The window put on its style sheet: the colours for what is drawn by hand."""
    INK.update(tokens, scale=float(scale))
    skins.dress(tokens, scale)


def words(tr):
    INK.update({k: tr("look." + k) for k in ("on", "off", "chosen", "least", "most")})
    cp.WORDS["tr"] = tr


def size(n):
    return max(1, round(n * INK["scale"]))


def ink(name):
    """A colour of the window: "#rrggbb" or "rgba(r, g, b, a)"."""
    text = str(INK.get(name, "#808080"))
    if text.startswith("rgba"):
        return QColor(*(int(x) for x in text[text.index("(") + 1:-1].split(",")))
    return QColor(text)


def look(widget, name):
    """One of the six; the style sheet reads it."""
    assert name in LOOKS, name
    if widget.property("look") != name:
        widget.setProperty("look", name)
        cp.repolish(widget)
    return widget


def sign(p, rect, kind, color):
    """One sign in its square."""
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    r = QRectF(rect)
    if kind in FLAT:
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawPolygon(QPolygonF([QPointF(r.x() + x * r.width(), r.y() + y * r.height()) for x, y in FLAT[kind]]))
    elif kind == BARS:
        for part in (0.22, 0.5, 0.78):
            y = r.y() + r.height() * part
            p.fillRect(QRectF(r.x() + r.width() * 0.1, y - 1, r.width() * 0.8, max(1.5, r.height() * 0.1)), color)
    elif kind in (TURN, BACK):
        turn = 1 if kind == TURN else -1               # the same arrow round, mirrored
        p.translate(r.center())
        p.scale(turn * r.width() / 14, r.height() / 14)
        p.setPen(QPen(color, 1.8, Qt.SolidLine, Qt.FlatCap))
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(-4.6, -4.2, 9.2, 9.2), 35 * 16, (290 if kind == TURN else 215) * 16)
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawPolygon(QPolygonF([QPointF(1.2, -1.6), QPointF(6.6, -0.6), QPointF(5.6, -6.2)]))
    elif kind == CROSS:
        arms.cross(p, r, color)
    elif kind in (SWORD, SHIELD):
        (arms.sword if kind == SWORD else arms.shield)(p, r, color)
    elif kind == TARGET:
        p.setPen(QPen(color, max(1.4, r.width() / 9)))
        side, c = r.width(), r.center()
        p.drawEllipse(c, side * 0.32, side * 0.32)
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            p.drawLine(QPointF(c.x() + dx * side * 0.2, c.y() + dy * side * 0.2), QPointF(c.x() + dx * side * 0.5, c.y() + dy * side * 0.5))
    elif kind == CHEVRONS:
        p.setPen(QPen(color, max(1.6, r.width() / 7), Qt.SolidLine, Qt.FlatCap, Qt.MiterJoin))
        for top in (0.12, 0.52):
            path = QPainterPath(QPointF(r.x() + 0.12 * r.width(), r.y() + (top + 0.36) * r.height()))
            path.lineTo(r.x() + 0.5 * r.width(), r.y() + top * r.height())
            path.lineTo(r.x() + 0.88 * r.width(), r.y() + (top + 0.36) * r.height())
            p.drawPath(path)
    p.restore()


def lamp(p, rect, on, enabled):
    """Hollow or full: on = a full circle with a thin second ring."""
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    r, ring = QRectF(rect), RING * INK["scale"]
    if on:
        p.setPen(QPen(ink("lamp"), 1))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(r.adjusted(-1.5, -1.5, 1.5, 1.5))
        p.setPen(Qt.NoPen)
        p.setBrush(ink("lamp"))
        p.drawEllipse(r.adjusted(0.5, 0.5, -0.5, -0.5))
    else:
        p.setPen(QPen(ink("muted" if enabled else "disabled_text"), ring))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(r.adjusted(ring / 2, ring / 2, -ring / 2, -ring / 2))
    p.restore()


def rank(p, rect, name):
    """The frame of a trained skill: advanced = a thin frame with two corner brackets, specialised = a thick one (ux7_skills)."""
    if skins.now() is not None:
        return skins.now().rank(p, rect, name, name == ADVANCED)
    p.save()
    line, r = ink("skill_adv_line" if name == ADVANCED else "skill_spec_line"), QRectF(rect)
    wash = QLinearGradient(r.topLeft(), r.topRight())
    first = QColor(line)
    first.setAlphaF(WASH)
    wash.setColorAt(0, first)
    first.setAlphaF(0)
    wash.setColorAt(0.6, first)
    p.fillRect(r.adjusted(2, 2, -2, -2), wash)
    wide = 1 if name == ADVANCED else 2
    low = 3 if name == ADVANCED else 4
    for x, y, w, h in ((r.x(), r.y(), r.width(), wide), (r.x(), r.y(), wide, r.height()), (r.right() - wide, r.y(), wide, r.height()),
                       (r.x(), r.bottom() - low, r.width(), low)):
        p.fillRect(QRectF(x, y, w, h), line)
    if name == ADVANCED:
        side, mark = size(CORNER), ink("skill_adv_mark")
        for x in (r.x(), r.right() - side):
            p.fillRect(QRectF(x, r.y(), side, 2), mark)
        for x in (r.x(), r.right() - 2):
            p.fillRect(QRectF(x, r.y(), 2, side), mark)
    p.restore()
