"""Package 79 C: the geometry of a radial menu (wp/app/radial.py): 1, 4, 8, 12, 13 items, the borders of the angles, the edge
and the corner of a screen, the interface scale 100 / 150 %. Run: python Wp_claude/tests/model/test_pkg79b.py"""
import math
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


def whole(ring):
    """Every content box lies in its own sector and touches no other."""
    w, h = ring.content
    own = all(geo.inside(x + sx * w / 2, y + sy * h / 2, i, ring) for i, (x, y) in enumerate(ring.centres)
              for sx in (-1, 1) for sy in (-1, 1))
    return own and all(abs(a[0] - b[0]) >= w or abs(a[1] - b[1]) >= h
                       for i, a in enumerate(ring.centres) for b in ring.centres[i + 1:])


def at(ring, deg, far=100.0):
    """The sector picked by the mouse `deg` degrees clockwise from up."""
    return geo.pick(far * math.sin(math.radians(deg)), -far * math.cos(math.radians(deg)), ring)


@S.case("counts", "1 to 12 sectors: every content lies in its own sector; the wheel of 12 fits a 1024 x 768 screen",
        ([True] * 12, True))
def _():
    rings = [geo.wheel(n) for n in range(1, 13)]
    return [whole(r) for r in rings], 2 * geo.wheel(12).outer <= 768


@S.case("equal", "equal sectors, the first centred at the top, then clockwise, on one true circle", (90.0, True, True))
def _():
    ring = geo.wheel(4)
    far = {round(math.hypot(x, y), 3) for x, y in ring.centres}
    signs = [(round(x / 10) and (1 if x > 0 else -1), round(y / 10) and (1 if y > 0 else -1)) for x, y in ring.centres]
    return ring.step, signs == [(0, -1), (1, 0), (0, 1), (-1, 0)], len(far) == 1 and ring.half == (ring.outer, ring.outer)


@S.case("six", "six sectors as on the owner's drawing: the top one spans 30 degrees to each side", (0, 0, 1, 5, 3))
def _():
    ring = geo.wheel(6)
    return at(ring, -29), at(ring, 29), at(ring, 31), at(ring, -31), at(ring, 180)


@S.case("thirteen", "13 items = two wheels of 12 and 1; none = one empty wheel", ([12, 1], [0], 12))
def _():
    return [len(c) for c in geo.pages(list(range(13)), rm.PAGE_ITEMS)], [len(c) for c in geo.pages([], 12)], rm.PAGE_ITEMS


@S.case("borders", "four items: the border between top and right is 45 degrees: just before = top, just after = right; "
        "the grey middle = nothing; far beyond the wheel still by direction", (0, 1, 3, None, 0))
def _():
    ring = geo.wheel(4)
    return at(ring, 44), at(ring, 46), at(ring, -60), at(ring, 10, ring.inner - 1), at(ring, 0, 5000)


@S.case("eight", "eight items: the direction of every sector picks that sector", list(range(8)))
def _():
    ring = geo.wheel(8)
    return [geo.pick(x * 0.6, y * 0.6, ring) for x, y in ring.centres]


@S.case("edges", "the cursor at an edge or a corner: the wheel moves inwards and stays whole; in the middle it is round "
        "the cursor", ((683, 384), (306, 306), (1060, 462), True))
def _():
    half = (306, 306)
    middle = geo.place((683, 384), half, SCREEN)
    top_left = geo.place((0, 0), half, SCREEN)
    low_right = geo.place((1366, 768), half, SCREEN)
    second = geo.place((1900, 500), half, (1366, 0, 1920, 1080))
    return middle, top_left, low_right, second == (1900, 500)


@S.case("too-big", "a menu larger than the screen stands in the middle of it", (400, 300))
def _():
    return geo.place((10, 10), (500, 400), (0, 0, 800, 600))


@S.case("scale", "the interface scale 150 %: the wheel and the contents 1.5 times", (1.5, 1.5, 1.5, True))
def _():
    a, b = geo.wheel(12, 1.0), geo.wheel(12, 1.5)
    return round(b.outer / a.outer, 2), round(b.content[0] / a.content[0], 2), round(b.inner / a.inner, 2), whole(b)


@S.case("outside", "beyond the circle = outside, also in the corner of its square", (False, True, True))
def _():
    ring = geo.wheel(8)
    r = ring.outer
    return geo.outside(r - 1, 0, ring), geo.outside(r + 1, 0, ring), geo.outside(0.8 * r, -0.8 * r, ring)


@S.case("beside", "the plate with the details: right of the wheel; near the right edge left of it; never off the screen",
        (True, True, True))
def _():
    ring = geo.wheel(4)
    size = (300, 200)
    wide = (0, 0, 1920, 1080)
    x, _y = geo.beside((500, 500), ring, size, wide)
    left, _y = geo.beside((1700, 500), ring, size, wide)
    nx, ny = geo.beside((400, 190), ring, size, (0, 0, 800, 600))
    return x == 500 + ring.outer + geo.PLATE_GAP, left == 1700 - ring.outer - geo.PLATE_GAP - 300, \
        0 <= nx <= 500 and 0 <= ny <= 400


if __name__ == "__main__":
    sys.exit(S.run())
