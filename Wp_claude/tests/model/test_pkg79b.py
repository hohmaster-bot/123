"""Package 79 C: the geometry of a radial menu (wp/app/radial.py): 1, 4, 8, 12, 13 items, the borders of the angles, the edge
and the corner of a screen, the interface scale 100 / 150 %. Run: python Wp_claude/tests/model/test_pkg79b.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "core"))
from _runner import Suite  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
from wp.app import radial as geo  # noqa: E402
from wp.app import radial_data as rm  # noqa: E402

S = Suite("test_pkg79b")
SCREEN = (0, 0, 1366, 768)


def apart(ring):
    """No plate on another one, none in the middle."""
    (w, h), (mw, mh) = ring.plate, ring.middle
    return all(abs(a[0] - b[0]) >= w or abs(a[1] - b[1]) >= h
               for i, a in enumerate(ring.centres) for b in ring.centres[i + 1:]) and all(
        abs(x) >= (w + mw) / 2 or abs(y) >= (h + mh) / 2 for x, y in ring.centres)


def quarter(ring, i):
    """Where the plate stands from the middle: (-1 / 0 / 1 across, down)."""
    x, y = ring.centres[i]
    return int(round(x)) and (1 if x > 0 else -1), int(round(y)) and (1 if y > 0 else -1)


@S.case("counts", "1 to 12 plates: none touches another or the middle; 12 fit a 1024 x 768 screen", ([True] * 12, True))
def _():
    rings = [geo.layout(n) for n in range(1, 13)]
    wide, high = geo.layout(12).half
    return [apart(r) and r.middle[0] >= 300 and r.middle[1] >= 200 for r in rings], 2 * wide <= 1024 and 2 * high <= 768


@S.case("four", "four items: top, right, bottom, left, clockwise", [(0, -1), (1, 0), (0, 1), (-1, 0)])
def _():
    ring = geo.layout(4)
    return [quarter(ring, i) for i in range(4)]


@S.case("thirteen", "13 items = two circles of 12 and 1; none = one empty circle", ([12, 1], [0], 12))
def _():
    return [len(c) for c in geo.pages(list(range(13)), rm.PAGE_ITEMS)], [len(c) for c in geo.pages([], 12)], rm.PAGE_ITEMS


@S.case("borders", "four items: the border between top and right is 45 degrees: just before = top, just after = right; the "
        "dead circle = nothing", (0, 1, 3, None, 0))
def _():
    ring = geo.layout(4)

    def at(deg, far=100.0):
        import math
        return geo.pick(far * math.sin(math.radians(deg)), -far * math.cos(math.radians(deg)), ring)

    return at(44), at(46), at(-60), at(10, ring.dead - 1), at(0, 5000)


@S.case("eight", "eight items on an ellipse: the direction of every plate picks that plate", list(range(8)))
def _():
    ring = geo.layout(8)
    return [geo.pick(x * 0.4, y * 0.4, ring) for x, y in ring.centres]


@S.case("edges", "the cursor at an edge or a corner: the menu moves inwards and stays whole; in the middle it is round the "
        "cursor", ((683, 384), (454, 271), (912, 497), True))
def _():
    half = (454, 271)
    middle = geo.place((683, 384), half, SCREEN)
    top_left = geo.place((0, 0), half, SCREEN)
    low_right = geo.place((1366, 768), half, SCREEN)
    second = geo.place((1900, 500), half, (1366, 0, 1920, 1080))
    return middle, top_left, low_right, second == (1900, 500)


@S.case("too-big", "a menu larger than the screen stands in the middle of it", (400, 300))
def _():
    return geo.place((10, 10), (500, 400), (0, 0, 800, 600))


@S.case("scale", "the interface scale 150 %: everything 1.5 times, the same order", (1.5, 1.5, True))
def _():
    a, b = geo.layout(12, 1.0), geo.layout(12, 1.5)
    return round(b.plate[0] / a.plate[0], 2), round(b.dead / a.dead, 2), apart(b)


@S.case("outside", "beyond the plates = outside; on a plate = inside", (False, True, True))
def _():
    ring = geo.layout(8)
    w, h = ring.half
    return geo.outside(w - 1, 0, ring), geo.outside(w + 1, 0, ring), geo.outside(0, -h - 1, ring)


if __name__ == "__main__":
    S.run()
