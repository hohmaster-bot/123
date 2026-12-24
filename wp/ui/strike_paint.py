"""How the wheel of the attacks looks (package 87A M6b): the kinds round the middle, the weapons behind the lit kind with
their small circles. What cannot be pressed has a dashed line and says so in the plate (colour is never the only sign)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPainterPath, QPen

from wp.app import quick_cells as qc
from wp.app import strike_wheel as sw
from wp.ui.radial_paint import CROSS, HALF_AIR, LINE, QUARTER, SEEN

MOST_LINES, FEWEST = 3, 2              # of a kind; letters of a word on each side of a hyphen
NAME, LEAST, SMALLEST = 12, 11, 9      # px: a name and its least at 100 %; a wheel the player made smaller has smaller letters
PIC, AIR = 14, 3                       # px at 100 %: the picture of a weapon; between a name and the lines
WIDEST = 86                            # px at 100 %: the widest name of a kind


def _font(menu, size=NAME, bold=False):
    f = menu._font("caption", bold)
    f.setPixelSize(max(SMALLEST, int(round(size * menu.disc.scale))))
    return f


def slice_of(menu, inner, outer, span):
    path, big, small = QPainterPath(), menu._circle(outer), menu._circle(inner)
    if span[1] - span[0] >= 2 * 2 * QUARTER:         # one kind: the whole ring
        path.addEllipse(big)
        path.addEllipse(small)
        return path
    start, sweep = QUARTER - span[0], -(span[1] - span[0])
    path.arcMoveTo(big, start)
    path.arcTo(big, start, sweep)
    path.arcTo(small, start + sweep, -sweep)
    path.closeSubpath()
    return path


def _least(menu):
    return max(SMALLEST, int(round(LEAST * menu.disc.scale)))


def _word(menu, p, box, text, font, color):
    """One line in the middle of the box: a little smaller while it does not fit, then cut with dots (the plate has it whole)."""
    while QFontMetrics(font).horizontalAdvance(text) > box.width() and font.pixelSize() > _least(menu):
        font.setPixelSize(font.pixelSize() - 1)
    p.setFont(font)
    p.setPen(color)
    p.drawText(box, Qt.AlignCenter, QFontMetrics(font).elidedText(text, Qt.ElideRight, int(box.width())))


def broken(text, m, wide):
    """The lines of the name of a kind: by words; a word too long for its line goes on in the next one after a hyphen."""
    lines, words = [], str(text).split()
    while words and len(lines) < MOST_LINES:
        word = words.pop(0)
        cut = len(word)
        while cut > FEWEST and m.horizontalAdvance(word[:cut] + "-" * (cut < len(word))) > wide:
            cut -= 1
        if cut < len(word):
            cut = min(cut, len(word) - FEWEST)
            words.insert(0, word[cut:])
            word = word[:cut] + "-"
        else:
            while words and m.horizontalAdvance(word + " " + words[0]) <= wide:
                word += " " + words.pop(0)
        lines.append(word)
    if words and lines:
        lines[-1] += " " + " ".join(words)
    return [m.elidedText(x, Qt.ElideRight, int(wide)) for x in lines]


def _kind(menu, p, i, k):
    d, lit = menu.disc, i == menu.spot.kind and menu.spot.zone != sw.MIDDLE
    span = (i * d.step - d.step / 2, i * d.step + d.step / 2)
    p.setBrush(menu._color("accent", menu.alpha) if lit else menu._color("surface", int(menu.alpha * HALF_AIR)))
    p.setPen(QPen(menu._color("control_outline"), LINE, Qt.DashLine if k.dim else Qt.SolidLine))
    p.drawPath(slice_of(menu, d.mid, d.kinds, span))
    font = _font(menu, bold=lit)
    m = QFontMetrics(font)
    far = (d.mid + d.kinds) / 2 + AIR * d.scale
    chord = 2 * far * sw.math.sin(sw.math.radians(min(QUARTER, d.step / 2))) - 2 * AIR
    wide = min(WIDEST * d.scale, chord)
    longest = max(k.name.split() or [""], key=len)
    while m.horizontalAdvance(longest) > wide and font.pixelSize() > _least(menu):       # smaller before it is cut
        font.setPixelSize(font.pixelSize() - 1)
        m = QFontMetrics(font)
    lines = broken(k.name, m, wide)
    x, y = sw.polar(far, i * d.step)
    top = menu.centre.y() + y - len(lines) * m.height() / 2
    ink = menu._color("accent_text" if lit else "muted" if k.dim else "text")
    for n, line in enumerate(lines):
        _word(menu, p, QRectF(menu.centre.x() + x - wide / 2, top + n * m.height(), wide, m.height()), line, font, ink)


def _circle(menu, p, at, text, lit, dim=False, strong=False):
    r, c = menu.disc.circle, QPointF(menu.centre.x() + at[0], menu.centre.y() + at[1])
    p.setBrush(menu._color("accent" if lit else "background", menu.alpha))
    p.setPen(QPen(menu._color("accent" if strong else "control_outline"), LINE if strong or lit else 1,
                  Qt.DashLine if dim else Qt.SolidLine))
    p.drawEllipse(c, r - 1, r - 1)
    ink = menu._color("accent_text" if lit else "muted" if dim else "text")
    _word(menu, p, QRectF(c.x() - r + LINE, c.y() - r, 2 * (r - LINE), 2 * r), text, _font(menu, bold=lit), ink)


def _circles(menu, p, places, w, part, fresh=False):
    words = {sw.HIT: w.hit, sw.HURT: menu.win.tr("strike.wheel.hurt")}
    words.update({sw.BOOST + b[0]: b[1] for b in w.boosts})
    for key, at in places.items():
        _circle(menu, p, at, words[key], key == part, bool(w.why), fresh and key == sw.HURT)


def _picture(menu, p, box, w, ink):
    menu._picture(p, box, qc.State(w.name, picture=w.picture, mark=w.mark), ink)


def _weapon(menu, p, span, w, lit, part):
    d = menu.disc
    p.setBrush(menu._color("surface", menu.alpha))
    p.setPen(QPen(menu._color("accent" if lit else "control_outline"), LINE, Qt.DashLine if w.why else Qt.SolidLine))
    p.drawPath(slice_of(menu, d.kinds, d.cells, span))
    x, y, wide, _h = sw.box(d, span)
    ink, side = menu._color("muted" if w.why else "text"), PIC * d.scale
    left, top = menu.centre.x() + x, menu.centre.y() + y - 1
    _picture(menu, p, QRectF(left, top, side, side), w, ink)
    _word(menu, p, QRectF(left + side + 1, top, wide - side - 1, sw.NAME_H * d.scale), w.name, _font(menu, bold=lit and not part), ink)
    _circles(menu, p, sw.circles(d, span, w), w, part)


def _middle(menu, p):
    d, c = menu.disc, menu.centre
    p.setBrush(menu._color("surface" if menu.again else "muted", menu.alpha))
    p.setPen(QPen(menu._color("control_outline"), LINE))
    p.drawEllipse(menu._circle(d.mid - LINE))
    if not menu.again:                 # as every wheel: the middle cancels
        arm = CROSS * d.scale
        p.setPen(QPen(menu._color("background"), LINE + 1, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(c.x() - arm, c.y() - arm), QPointF(c.x() + arm, c.y() + arm))
        p.drawLine(QPointF(c.x() - arm, c.y() + arm), QPointF(c.x() + arm, c.y() - arm))
        return
    kind, w = menu.again
    ink, side = menu._color("text"), PIC * d.scale
    _picture(menu, p, QRectF(c.x() - side / 2, c.y() - d.mid + AIR * d.scale, side, side), w, ink)
    wide, high = d.mid * 1.4, sw.NAME_H * d.scale
    name = w.name if kind.key[0] == sw.ORDINARY else kind.name
    _word(menu, p, QRectF(c.x() - wide / 2, c.y() - d.circle - high, wide, high), name, _font(menu), ink)
    part = menu.spot.part if menu.spot.zone == sw.MIDDLE else ""
    _circles(menu, p, sw.middle(d, w), w, part, menu.fresh)


def paint(menu):
    p = QPainter(menu)
    p.setRenderHint(QPainter.Antialiasing)
    p.fillRect(menu.rect(), QColor(0, 0, 0, SEEN))    # nearly nothing: a click there still comes here
    for i, k in enumerate(menu.kinds):
        _kind(menu, p, i, k)
    s = menu.spot
    if 0 <= s.kind < len(menu.kinds) and s.zone != sw.MIDDLE:
        k = menu.kinds[s.kind]
        for n, (span, w) in enumerate(zip(sw.row(menu.disc, s.kind, len(k.weapons)), k.weapons)):
            _weapon(menu, p, span, w, n == s.weapon, s.part if n == s.weapon else "")
    _middle(menu, p)
    if len(menu.pages) > 1:
        x, y = menu.centre.x(), menu.centre.y() - menu.disc.kinds - 2 * LINE
        for n in range(len(menu.pages)):
            p.setPen(Qt.NoPen)
            p.setBrush(menu._color("accent" if n == menu.page else "control_outline"))
            p.drawEllipse(QPointF(x + (n - (len(menu.pages) - 1) / 2) * CROSS, y), AIR, AIR)
    menu._side(p)
    p.end()
