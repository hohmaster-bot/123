"""The geometry of a radial menu (package 79 C), Qt-free. All numbers in px of the screen at 100 % of Windows (Qt's logical
px; a 150 % monitor draws them larger by itself); scale = the scale of the program's interface.

layout(n, scale) -> Ring: where the n plates stand (from the centre, 0 = the first one on top, then clockwise), on an ellipse
wide enough that no two plates touch and the centre holds the text of an item.
pick(dx, dy, ring) -> the number of the item in the direction of (dx, dy) from the centre; None inside the dead circle.
outside(dx, dy, ring) = beyond the menu (a click there cancels). place(cursor, size, screen) -> the centre of a window of
`size` round the cursor, moved inwards on the screen. pages(items, per) -> the items by circles."""
import math
from typing import NamedTuple, Tuple

PLATE_W, PLATE_H = 188, 58             # a plate of an item
GAP = 6                                # least air between two plates
RX, RY = 300, 205                      # the least half axes
MIDDLE_W, MIDDLE_H = 390, 270          # the place of the text in the middle: no plate comes into it
GROW_X, GROW_Y = 10, 6                 # the step when two plates touch
DEAD = 56                              # the radius of the middle: nothing is chosen there
FULL = 360.0


class Ring(NamedTuple):
    centres: Tuple[Tuple[float, float], ...]    # of the plates, from the middle of the menu
    rx: float
    ry: float
    plate: Tuple[float, float]
    dead: float
    middle: Tuple[float, float]                  # (width, height) of the free place between the plates

    @property
    def half(self):
        """(half the width, half the height) of the whole menu."""
        return self.rx + self.plate[0] / 2, self.ry + self.plate[1] / 2


def _at(n, rx, ry):
    return tuple((rx * math.sin(math.radians(i * FULL / n)), -ry * math.cos(math.radians(i * FULL / n)))
                 for i in range(n))


def _touch(centres, w, h, gap, middle):
    """Two plates, or a plate and the middle, closer than `gap`."""
    return any(abs(a[0] - b[0]) < w + gap and abs(a[1] - b[1]) < h + gap
               for i, a in enumerate(centres) for b in centres[i + 1:]) or any(
        abs(x) < (w + middle[0]) / 2 + gap and abs(y) < (h + middle[1]) / 2 + gap for x, y in centres)


def layout(n, scale=1.0):
    w, h, gap = PLATE_W * scale, PLATE_H * scale, GAP * scale
    rx, ry, middle = RX * scale, RY * scale, (MIDDLE_W * scale, MIDDLE_H * scale)
    centres = _at(n, rx, ry) if n else ()
    while _touch(centres, w, h, gap, middle):
        rx, ry = rx + GROW_X * scale, ry + GROW_Y * scale
        centres = _at(n, rx, ry)
    return Ring(centres, rx, ry, (w, h), DEAD * scale, middle)


def angle(dx, dy):
    """Degrees clockwise from "up", 0..360."""
    return math.degrees(math.atan2(dx, -dy)) % FULL


def pick(dx, dy, ring):
    """The nearest item by angle: the mouse need not reach it."""
    if not ring.centres or math.hypot(dx, dy) < ring.dead:
        return None
    here = angle(dx, dy)

    def off(i):
        d = abs(angle(*ring.centres[i]) - here) % FULL
        return min(d, FULL - d)

    return min(range(len(ring.centres)), key=lambda i: (round(off(i), 6), i))


def outside(dx, dy, ring):
    w, h = ring.half
    return abs(dx) > w or abs(dy) > h


def place(cursor, half, screen):
    """The middle of the menu: the cursor, moved so that the menu (half sizes) stays on the screen (x, y, width, height); a
    menu larger than the screen stands in the middle of it."""
    out = []
    for c, r, start, size in zip(cursor, half, screen[:2], screen[2:]):
        out.append(start + size / 2 if 2 * r >= size else min(max(c, start + r), start + size - r))
    return tuple(out)


def pages(items, per):
    """The items by circles of at most `per`; no items = one empty circle."""
    return tuple(tuple(items[i:i + per]) for i in range(0, len(items), per)) or ((),)
