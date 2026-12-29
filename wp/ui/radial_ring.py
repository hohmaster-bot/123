"""The outer ring of a radial menu on the screen (package 83 F; UI/DESIGN_SYSTEM.md 10.5): a thin circle as soon as the
wheel is open and a sector has ways; the cells of the lit sector behind it, between its lines. An attack shows name and
price, a maneuver the picture of the weapon and the number. A cell that cannot be pressed has a dashed line and says so
(colour is never the only sign). The geometry: wp/app/radial.py; the ways: wp/app/radial_ways.py."""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QFontMetrics, QPainterPath, QPen

from wp.app import quick_cells as qc
from wp.app import radial as geo
from wp.app import radial_ways as rw
from wp.app import strikes as st
from wp.ui import roll_copy as rc

LEAST = 12                              # px: no text is smaller
NAME_W, NAME_H = 80, 54                 # px at 100 %: the box of a cell with a name
ICON_W, ICON_H, ICON = 48, 52, 28       # px at 100 %: the box of a cell with a picture, the picture
LINE, QUARTER = 2, 90.0


def arc(menu, i):
    return geo.ARC_NAME if menu.circles[menu.page][i]["kind"] in (qc.ATTACK, qc.SPELL) else geo.ARC_ICON


def pages(menu, i):
    """The ways of the sector i by ring pages; () = none. The pages turn only when the player switched that on
    (package 84, off by default): else one page, what does not fit is in the attack list."""
    ways = menu.ways_of[i] if i < len(menu.ways_of) else ()
    if not ways:
        return ()
    if aimed(menu, i):
        return (ways,)
    per = geo.per_page(menu.ring, arc(menu, i))
    return geo.pages(ways if menu.scroll else rw.fitted(ways, per), per)


def halved(menu, i):
    """A spell with a roll to hit (package 87B): its parts always stand behind it."""
    return menu.circles[menu.page][i]["kind"] == qc.SPELL and not aimed(menu, i)


def aimed(menu, i):
    """A spell that can go to others (package 96.2): "To another" and the creatures over the lit sector."""
    return any(w.do[0] in rw.WHOM for w in menu.ways_of[i])


def page_line(menu, i):
    """["Page 1 of 2 ..."] while the sector has more than one page."""
    n = len(pages(menu, i))
    return [menu.win.tr("radial.ring_page", n=menu.ring_page.get(i, 0) % n + 1, all=n)] if n > 1 else []


def press(win, run, way):
    """What a press of the cell does; run = the run of the page that says the journal line."""
    kind, *ids = way.do
    if kind in rw.WHOM:
        from wp.ui import cast_ui
        return cast_ui.others(win, run, ids[0], None) if kind == rw.LIST else cast_ui.cast(win, run, ids[0], tuple(ids[1:]))
    if kind == rw.CAST:
        from wp.ui import run_action
        return run_action.cast(win, win.session, win.tr, run, ids[0])[0]
    if kind == rw.HURT:
        return rc.throw_damage(win, run, st.spell_now(win.tr, win.session, *ids))
    if kind == rw.STANDARD:
        return rc.copy_standard(win, ids[0], ids[1], run)
    if kind in (rw.SPECIAL, rw.MANEUVER):
        return rc.copy_maneuver(win, ids[0], run=run, record=ids[1])
    return rc.copy_attack(win, run, ids[0], kind)


def _path(menu, span):
    outer, inner = menu._circle(geo.reach(menu.ring)), menu._circle(menu.ring.outer)
    start, sweep = QUARTER - span[0], -(span[1] - span[0])      # Qt counts from "right", against the clock
    path = QPainterPath()
    path.arcMoveTo(outer, start)
    path.arcTo(outer, start, sweep)
    path.arcTo(inner, start + sweep, -sweep)
    path.closeSubpath()
    return path


def _font(menu, size, bold=False):
    """The font of the interface; on a wheel made smaller for a small screen it is smaller too, never under LEAST."""
    f = menu._font(size, bold)
    f.setPixelSize(max(LEAST, int(round(f.pixelSize() * min(1.0, geo.factor(menu.ring) / menu.scale)))))
    return f


def two_lines(text, metrics, width):
    """The words in at most two lines of this width; what does not fit is cut with dots."""
    words, first = str(text).split(), []
    while words and (not first or metrics.horizontalAdvance(" ".join(first + words[:1])) <= width):
        first.append(words.pop(0))
    lines = [" ".join(first)] + ([" ".join(words)] if words else [])
    return [metrics.elidedText(x, Qt.ElideRight, int(width)) for x in lines]


def _lines(p, box, lines, font, color):
    """Lines of text centred, one under another from the top of the box; returns the bottom."""
    p.setFont(font)
    p.setPen(color)
    height, y = QFontMetrics(font).height(), box.y()
    for line in lines:
        p.drawText(QRectF(box.x(), y, box.width(), height), Qt.AlignHCenter | Qt.AlignVCenter, line)
        y += height
    return y


def box_of(menu, i, span):
    """Where the content of a cell stands (of the window)."""
    f = geo.factor(menu.ring)
    w, h = (NAME_W, NAME_H) if arc(menu, i) == geo.ARC_NAME else (ICON_W, ICON_H)
    x, y = geo.cell_centre(menu.ring, span)
    return QRectF(menu.centre.x() + x - w * f / 2, menu.centre.y() + y - h * f / 2, w * f, h * f)


def _cell(menu, p, i, k, span, way):
    lit = i == menu.lit_index and k == menu.lit_way
    p.setBrush(menu._color("accent" if lit else "surface", menu.alpha))
    p.setPen(QPen(menu._color("control_outline"), LINE, Qt.DashLine if way.dim else Qt.SolidLine))
    p.drawPath(_path(menu, span))
    ink = menu._color("accent_text" if lit else "muted" if way.dim else "text")
    quiet = menu._color("accent_text" if lit else "warning" if way.dim else "muted")
    if halved(menu, i):
        x, y = geo.cell_centre(menu.ring, span)
        far = (menu.ring.outer + geo.reach(menu.ring)) / 2
        wide = 2 * far * geo.math.sin(geo.math.radians(min(QUARTER, (span[1] - span[0]) / 2))) - 2 * LINE
        font = _font(menu, "caption", True)
        high = QFontMetrics(font).height()
        text = QFontMetrics(font).elidedText(way.number, Qt.ElideRight, int(wide))
        _lines(p, QRectF(menu.centre.x() + x - wide / 2, menu.centre.y() + y - high / 2, wide, high), [text], font, ink)
        return
    box = box_of(menu, i, span)
    if arc(menu, i) == geo.ARC_NAME:
        font, small = _font(menu, "caption", True), _font(menu, "caption")
        names = two_lines(way.name, QFontMetrics(font), box.width())
        under = menu.win.tr("radial.blocked") if way.dim else way.price
        tall = len(names) * QFontMetrics(font).height() + QFontMetrics(small).height()
        top = QRectF(box.x(), box.center().y() - tall / 2, box.width(), tall)
        y = _lines(p, top, names, font, ink)
        metrics = QFontMetrics(small)
        _lines(p, QRectF(box.x(), y, box.width(), metrics.height()),
               [metrics.elidedText(under, Qt.ElideRight, int(box.width()))], small, quiet)
        return
    side = ICON * geo.factor(menu.ring)
    st = way if way.picture else None
    menu._picture(p, QRectF(box.center().x() - side / 2, box.y(), side, side),
                  qc.State(way.name, picture=st.picture if st else "", mark=way.mark), ink)
    font = _font(menu, "body", True)
    number = menu.win.tr("radial.blocked") if way.dim else way.number
    _lines(p, QRectF(box.x(), box.y() + side, box.width(), box.height() - side), [number], font, ink)


def paint(menu, p):
    """The thin circle, and the cells of the lit sector."""
    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(menu._color("control_outline"), 1))
    p.drawEllipse(menu._circle(geo.reach(menu.ring)))
    alone = menu.lit_index is not None and aimed(menu, menu.lit_index)     # its places go over the neighbours: their parts step back
    for i in range(len(menu.ways_of)):
        if halved(menu, i) and not alone:
            for k, (span, way) in enumerate(zip(menu.cells_of(i), menu.ways_of[i])):
                _cell(menu, p, i, k, span, way)
    i = menu.lit_index
    if i is None or halved(menu, i) or not pages(menu, i):
        return
    found = pages(menu, i)
    for k, (span, way) in enumerate(zip(menu.cells_of(i), found[menu.ring_page.get(i, 0) % len(found)])):
        _cell(menu, p, i, k, span, way)
