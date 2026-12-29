"""How the wheel of the attacks looks (package 87B B-1.8). One look for the middle, the ring and the boosts: the picture of the
WEAPON (accent colour) always left, beside it the picture of the TECHNIQUE, under them the name in at most two lines. What
cannot be pressed has a dashed line and says so in the plate (colour is never the only sign)."""
from PySide6.QtCore import QPointF, QRect, QRectF, Qt
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPainterPath, QPen

from wp.app import icons as ic
from wp.app import quick_cells as qc
from wp.app import roll_read as rr
from wp.app import strike_wheel as sw
from wp.ui import ns_look as lk
from wp.ui.radial_paint import CROSS, HALF_AIR, LINE, QUARTER, SEEN

SIGNS = {ic.SLOT_MARK + sw.AIMED: lk.TARGET, ic.SLOT_MARK + sw.AGGRESSIVE: lk.CHEVRONS}
PAIR = " / "                          # between the two numbers of a pair of weapons
BOOST = "s:boost"                      # the picture of a boost without its own one
FEWEST = 2                             # letters of a word on each side of a hyphen
NAME, LEAST, SMALLEST = 12, 11, 9      # px: a name and its least at 100 %; a wheel the player made smaller has smaller letters
PIC, AIR, LITTLE = 20, 3, 16           # px at 100 %: a picture; between two of them; the picture of a boost
PLACES = tuple(n / 100 for n in range(36, 72, 4))      # where the content of a slice may stand between its two lines
EDGE, TOP = 0.35, 0.28                 # what the round edge of the middle takes from its words, as a part of the radius
WIDEST = 88                            # px at 100 %: the widest name of a cell


def _font(menu, size=NAME, bold=False):
    f = menu._font("caption", bold)
    f.setPixelSize(max(SMALLEST, int(round(size * menu.disc.scale))))
    return f


def slice_of(menu, inner, outer, span):
    path, big, small = QPainterPath(), menu._circle(outer), menu._circle(inner)
    if span[1] - span[0] >= 2 * 2 * QUARTER:         # one cell: the whole ring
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


def _holds(menu, inner, outer, span, centre, wide, high):
    """Is a box of this size round the point inside the slice?"""
    cx, cy = centre.x() - menu.centre.x(), centre.y() - menu.centre.y()
    for x in (cx - wide / 2, cx, cx + wide / 2):
        for y in (cy - high / 2, cy, cy + high / 2):
            if not inner <= sw.math.hypot(x, y) <= outer:
                return False
            if span[1] - span[0] < 2 * QUARTER and (sw.geo.angle(x, y) - span[0]) % sw.geo.FULL > span[1] - span[0]:
                return False
    return True


def room(menu, inner, outer, span, high, top=0.0, narrow=0.0):
    """(centre, width) of the widest box of this height inside a slice, looked for along the middle line; its upper `top` px
    need only the width `narrow` (the pictures over a name)."""
    d, best = menu.disc, (None, 0)
    for part in PLACES:
        c = _at(menu, inner + (outer - inner) * part, sum(span) / 2)
        head, body = QPointF(c.x(), c.y() - (high - top) / 2), QPointF(c.x(), c.y() + top / 2)
        if top and not _holds(menu, inner, outer, span, head, narrow, top):
            continue
        wide = WIDEST * d.scale
        while wide > best[1] and not _holds(menu, inner, outer, span, body, wide, high - top):
            wide -= 1
        if wide > best[1]:
            best = (c, wide)
    return best if best[0] is not None else (_at(menu, (inner + outer) / 2, sum(span) / 2), LEAST * d.scale)


def _word(menu, p, box, text, font, color):
    """One line in the middle of the box: a little smaller while it does not fit, then cut with dots (the plate has it whole)."""
    while QFontMetrics(font).horizontalAdvance(text) > box.width() and font.pixelSize() > _least(menu):
        font.setPixelSize(font.pixelSize() - 1)
    p.setFont(font)
    p.setPen(color)
    p.drawText(box, Qt.AlignCenter, QFontMetrics(font).elidedText(text, Qt.ElideRight, int(box.width())))


def broken(text, m, wide, most=2):
    """The lines of a name: by words; a word too long for its line goes on in the next one after a hyphen; the rest is cut."""
    lines, words = [], str(text).split()
    while words and len(lines) < most:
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


def _face(menu, p, centre, arm, mark, name, wide, ink, weapon_ink, most=2, small=""):
    """The one look: the pictures side by side, under them the name; small = one more quiet line (the weapon in the middle)."""
    d = menu.disc
    side, air = PIC * d.scale, AIR * d.scale
    font = _font(menu)
    m = QFontMetrics(font)
    longest = max(name.split() or [""], key=len)
    while m.horizontalAdvance(longest) > wide and font.pixelSize() > _least(menu):       # smaller before it is cut
        font.setPixelSize(font.pixelSize() - 1)
        m = QFontMetrics(font)
    lines = broken(name, m, wide, most)
    high = side + (len(lines) + bool(small)) * m.height()
    left, top = centre.x() - (side * (1 + bool(mark)) + air * bool(mark)) / 2, centre.y() - high / 2
    menu._picture(p, QRectF(left, top, side, side), qc.State(arm.name, picture=arm.picture, mark=arm.mark), weapon_ink)
    if mark in SIGNS:                  # package 96: the signs of the modes are those of the main screen
        lk.sign(p, QRect(int(left + side + air), int(top), int(side), int(side)), SIGNS[mark], ink)
    elif mark:
        menu._picture(p, QRectF(left + side + air, top, side, side), qc.State(name, mark=mark), ink)
    for n, line in enumerate(lines + ([small] if small else [])):
        _word(menu, p, QRectF(centre.x() - wide / 2, top + side + n * m.height(), wide, m.height()), line, type(font)(font),
              ink if n < len(lines) else menu._color("muted"))


def _at(menu, far, degrees):
    x, y = sw.polar(far, degrees)
    return QPointF(menu.centre.x() + x, menu.centre.y() + y)


def _part(menu, p, inner, outer, span, text, lit, dim, strong=False):
    """An outer part with one word: "+5", "Damage", "+1d8"."""
    p.setBrush(menu._color("accent" if lit else "background", menu.alpha))
    p.setPen(QPen(menu._color("accent" if strong else "control_outline"), LINE, Qt.DashLine if dim else Qt.SolidLine))
    p.drawPath(slice_of(menu, inner, outer, span))
    ink = menu._color("accent_text" if lit else "muted" if dim else "text")
    c, wide, lines = word_place(menu, inner, outer, span, text, lit)
    high = QFontMetrics(_font(menu, bold=lit)).height()
    for n, line in enumerate(lines):
        _word(menu, p, QRectF(c.x() - wide / 2, c.y() + (n - len(lines) / 2) * high, wide, high), line, _font(menu, bold=lit), ink)


def word_place(menu, inner, outer, span, text, bold=False):
    """(centre, width, lines) of the word of an outer part, inside its slice whichever way the slice looks; two numbers
    ("-3 / -7") that do not fit beside each other stand one under the other (package 93 3.5)."""
    least = _font(menu, bold=bold)
    high = QFontMetrics(least).height()
    least.setPixelSize(_least(menu))
    fits = QFontMetrics(least)
    pair = tuple(text.split(PAIR)) if PAIR in text else ()
    found = []
    for lines in ((text,),) + ((pair,) if pair else ()):
        c, wide = room(menu, inner, outer, span, high * len(lines))
        found.append((c, wide, lines))
        if max(fits.horizontalAdvance(x) for x in lines) <= wide:
            return found[-1]
    return found[0]


def _words(menu, cell):
    return {sw.HIT: cell.hit, sw.HURT: menu.win.tr("strike.wheel.hurt")}


def _cell(menu, p, i, cell, face):
    """face = False: the shapes and the outer words; True: the pictures and the name, over every shape."""
    d, s = menu.disc, menu.spot
    here = s.zone == sw.CELL and s.cell == i
    more = menu.is_more(cell)
    span, lit, dim = sw.span(d, i), here and s.part == sw.BOTH or here and more, bool(cell.why)
    p.setBrush(menu._color("accent", menu.alpha) if lit else menu._color("surface", int(menu.alpha * HALF_AIR)))
    p.setPen(QPen(menu._color("control_outline"), LINE, Qt.DashLine if dim else Qt.SolidLine))
    halves = sw.half_spans(d, i, cell)
    end = d.big if halves else d.halves
    if not face:
        p.drawPath(slice_of(menu, d.inner, end, span))
        words = _words(menu, cell)
        for part, where in halves.items():
            _part(menu, p, d.big, d.halves, where, words[part], here and s.part == part, dim)
        return
    ink = menu._color("accent_text" if lit else "muted" if dim else "text")
    line = QFontMetrics(_font(menu)).height()
    if more:
        c, wide = room(menu, d.inner, end, span, line)
        _word(menu, p, QRectF(c.x() - wide / 2, c.y() - line / 2, wide, line), menu.more_words(cell), _font(menu, bold=lit), ink)
        return
    side = PIC * d.scale
    least = _font(menu)
    least.setPixelSize(_least(menu))
    for lines in (1, 2):               # one line where the name fits in one
        c, wide = room(menu, d.inner, end, span, side + lines * line, side, side * (1 + bool(cell.mark)) + AIR)
        if QFontMetrics(least).horizontalAdvance(cell.short or cell.name) <= wide:
            break
    weapon_ink = menu._color("accent_text" if lit else "muted" if dim else "accent")
    _face(menu, p, c, menu.arm, cell.mark, cell.short or cell.name, wide, ink, weapon_ink)


def _ring(menu, p):
    """Behind the cell under the mouse: only what a boost changes."""
    d, s = menu.disc, menu.spot
    i = s.cell if s.zone in (sw.CELL, sw.RING) else menu.held_cell
    if i is None or not 0 <= i < len(menu.cells):
        return
    cell = menu.cells[i]
    for (k, part), span in zip(sw.ring_parts(cell), sw.ring_spans(d, i, cell)):
        b, lit = cell.boosts[k], s.zone == sw.RING and (s.boost, s.part) == (k, part) or cell.boosts[k].on
        dim = bool(cell.why or b.why)
        if part == sw.HIT or part == sw.HURT and b.hit:
            _part(menu, p, d.ring, d.reach, span, b.hit if part == sw.HIT else menu.win.tr("strike.wheel.hurt"), lit, dim, True)
            continue
        _part(menu, p, d.ring, d.reach, span, "", lit, dim, True)
        text, font = b.name if part == sw.BOTH else b.text, _font(menu, bold=lit)
        line, side = QFontMetrics(font).height(), LITTLE * d.scale
        c, wide = room(menu, d.ring, d.reach, span, side + line)
        ink = menu._color("accent_text" if lit else "muted" if dim else "text")
        top = c.y() - (side + line) / 2
        menu._picture(p, QRectF(c.x() - side / 2, top, side, side), qc.State(b.name, picture=b.picture, mark=BOOST), ink)
        _word(menu, p, QRectF(c.x() - wide / 2, top + side, wide, line), text, font, ink)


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
    cell, arm = menu.again
    part = menu.spot.part if menu.spot.zone == sw.MIDDLE else ""
    r, bar, parts = d.mid - LINE, sw.BAR * d.scale, cell.halves
    whole = QPainterPath()
    whole.addEllipse(menu._circle(r))
    places = {sw.BOTH: QRectF(c.x() - r, c.y() + bar, 2 * r, r - bar)}
    for n, x in enumerate(parts):
        places[x] = QRectF(c.x() - r + n * 2 * r / len(parts), c.y() - r, 2 * r / len(parts), r + bar)
    for key, box in places.items():
        cut = QPainterPath()
        cut.addRect(box)
        p.setBrush(menu._color("accent" if key == part else "surface", menu.alpha))
        p.setPen(QPen(menu._color("control_outline"), LINE))
        p.drawPath(whole.intersected(cut))
    words = _words(menu, cell)
    for n, x in enumerate(parts):      # the words stand nearer to the bar, where the circle is wide
        box = places[x]
        wide = box.width() - r * (EDGE if len(parts) > 1 else 2 * EDGE)
        left = box.left() + (box.width() - wide - AIR if n == 0 and len(parts) > 1 else AIR if len(parts) > 1 else r * EDGE)
        ink = menu._color("accent_text" if x == part else "accent" if x == sw.HURT and menu.fresh else "text")
        _word(menu, p, QRectF(left, box.top() + r * TOP, wide, box.height() - r * TOP), words[x], _font(menu, bold=x == part), ink)
    lit = part == sw.BOTH
    ink = menu._color("accent_text" if lit else "text")
    ordinary = cell.key[0] == sw.ORDINARY
    _face(menu, p, QPointF(c.x(), c.y() + (r + bar) / 2 - AIR), arm, cell.mark, arm.name if ordinary else cell.name, 1.4 * r, ink,
          menu._color("accent_text" if lit else "accent"), most=1, small=thrown(menu, arm) or ("" if ordinary else arm.name))


def thrown(menu, arm):
    """What the last throw of this weapon gave in this round: "15 . Hit" (package 95R, 96); "" = nothing was read."""
    m = rr.mark(menu.win.session, (rr.ATTACK, arm.rid))
    if m is None or not m.strikes:
        return ""
    if len(m.strikes) > 1:
        return "/".join(str(x.total) for x in m.strikes)
    x = m.strikes[0]
    return str(x.total) + (rr.DOT + menu.win.tr("roll_read." + x.hit) if x.hit else "")


def paint(menu):
    p = QPainter(menu)
    p.setRenderHint(QPainter.Antialiasing)
    p.fillRect(menu.rect(), QColor(0, 0, 0, SEEN))    # nearly nothing: a click there still comes here
    for face in (False, True):
        for i, cell in enumerate(menu.cells):
            _cell(menu, p, i, cell, face)
    _ring(menu, p)
    _middle(menu, p)
    menu._side(p)
    p.end()
