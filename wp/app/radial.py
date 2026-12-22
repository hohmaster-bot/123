"""The geometry of a radial menu (package 79 C; the owner's drawing: a wheel cut into equal sectors like a cake), Qt-free.
All numbers in px of the screen at 100 % of Windows (Qt's logical px; a 150 % monitor draws them larger by itself); scale =
the scale of the program's interface.

wheel(n, scale) -> Ring: a true circle of n equal sectors, the first one centred at the top, then clockwise; a round middle
(a press or a release there cancels). The wheel is as large as the content of a sector (picture, name, live line) needs.
pick(dx, dy, ring) -> the number of the sector in the direction of (dx, dy) from the centre; None inside the middle.
outside(dx, dy, ring) = beyond the wheel (a click there cancels). place(cursor, half, screen) -> the centre of a window
round the cursor, moved inwards on the screen. beside(...) -> where the small plate with the details of the lit item stands.
pages(items, per) -> the items by wheels."""
import math
from typing import NamedTuple, Tuple

CONTENT_W, CONTENT_H = 108, 86         # the content of a sector: picture, name (two lines), live line
OUTER = 190                            # the least radius of the wheel
INNER = 52                             # the radius of the grey middle
STEP, FINE = 5, 2                      # the steps of the search for the radius / for the place of the content
AIR = 3                                # between the content and the lines of its sector
PLATE_GAP = 8                          # between the wheel and the plate beside it
FULL = 360.0


class Ring(NamedTuple):
    outer: float
    inner: float
    count: int
    centres: Tuple[Tuple[float, float], ...]    # of the content of every sector, from the centre of the wheel
    content: Tuple[float, float]                # (width, height) of that content

    @property
    def half(self):
        """(half the width, half the height) of the whole wheel."""
        return self.outer, self.outer

    @property
    def step(self):
        """Degrees of one sector."""
        return FULL / max(1, self.count)


def angle(dx, dy):
    """Degrees clockwise from "up", 0..360."""
    return math.degrees(math.atan2(dx, -dy)) % FULL


def sector(dx, dy, count):
    """The number of the sector that holds this direction: the first one is centred at the top."""
    step = FULL / count
    return int((angle(dx, dy) + step / 2) // step) % count


def _centres(n, far):
    return tuple((far * math.sin(math.radians(i * FULL / n)), -far * math.cos(math.radians(i * FULL / n)))
                 for i in range(n))


def inside(x, y, i, ring, air=0.0):
    """Is the point at least `air` inside the sector i (its two straight lines, the middle, the outer line)?"""
    far = math.hypot(x, y)
    if not ring.inner + air <= far <= ring.outer - air:
        return False
    if ring.count == 1:
        return True
    off = abs((angle(x, y) - i * ring.step + FULL / 2) % FULL - FULL / 2)
    return off < ring.step / 2 and far * math.sin(math.radians(ring.step / 2 - off)) >= air


def _fits(ring, air):
    w, h = ring.content
    return all(inside(x + sx * w / 2, y + sy * h / 2, i, ring, air)
               for i, (x, y) in enumerate(ring.centres) for sx in (-1, 0, 1) for sy in (-1, 0, 1))


def wheel(n, scale=1.0):
    """The smallest wheel (from OUTER up) whose sectors hold their content; the content as near the middle of the ring
    between the two circles as it fits."""
    outer, inner, content = OUTER * scale, INNER * scale, (CONTENT_W * scale, CONTENT_H * scale)
    if not n:
        return Ring(outer, inner, 0, (), content)
    while True:
        middle = (outer + inner) / 2
        for far in sorted(_radii(inner, outer, FINE * scale), key=lambda r: (abs(r - middle), r)):
            ring = Ring(outer, inner, n, _centres(n, far), content)
            if _fits(ring, AIR * scale):
                return ring
        outer += STEP * scale


def _radii(inner, outer, step):
    r = inner
    while r <= outer:
        yield r
        r += step


def pick(dx, dy, ring):
    """The sector in the direction of the mouse: it need not reach it."""
    if not ring.count or math.hypot(dx, dy) < ring.inner:
        return None
    return sector(dx, dy, ring.count)


def outside(dx, dy, ring):
    return math.hypot(dx, dy) > ring.outer


def place(cursor, half, screen):
    """The middle of the menu: the cursor, moved so that the menu (half sizes) stays on the screen (x, y, width, height); a
    menu larger than the screen stands in the middle of it."""
    out = []
    for c, r, start, size in zip(cursor, half, screen[:2], screen[2:]):
        out.append(start + size / 2 if 2 * r >= size else min(max(c, start + r), start + size - r))
    return tuple(out)


def beside(centre, ring, size, screen):
    """(x, y) of the corner of the plate (size = width, height) with the details: right of the wheel, else left of it,
    else at the side of the screen with more room; level with the centre, inside the screen."""
    (cx, cy), (w, h), (sx, sy, sw, sh) = centre, size, screen
    gap = PLATE_GAP
    right, left = cx + ring.outer + gap, cx - ring.outer - gap - w
    if right + w <= sx + sw:
        x = right
    elif left >= sx:
        x = left
    else:
        x = sx + sw - w if sx + sw - cx >= cx - sx else sx
    return x, max(sy, min(cy - h / 2, sy + sh - h))


def pages(items, per):
    """The items by wheels of at most `per`; no items = one empty wheel."""
    return tuple(tuple(items[i:i + per]) for i in range(0, len(items), per)) or ((),)
